"""Import native SketchUp geometry and Classic materials into a Blender collection."""
import gzip
import hashlib
import json
import re
from array import array
from collections import Counter
from pathlib import Path

import bpy
from mathutils import Matrix


INCH = 0.0254


def linear_color(rgba):
    def channel(value):
        x = value / 255
        return x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4

    return tuple(channel(c) for c in rgba[:3]) + (rgba[3] / 255,)


def local_matrix(values):
    # SketchUp stores matrices column-major, with homogeneous scale at index 15.
    m = Matrix([[values[c * 4 + r] / values[15] for c in range(4)] for r in range(4)])
    m.translation *= INCH
    return m


class Palette:
    """One editable base shader per native paint, shared between side-specific slots."""
    def __init__(self, registry, directory, own):
        self.directory = directory
        self.own = own
        self.records = {record["name"]: record for record in registry["materials"].values()}
        self.groups = {}
        self.slots = {}
        self.images = {}
        self.defaults = registry["defaults"]
        for name in self.records:
            mat = self.material(name, name)
            mat.use_fake_user = True

    def record(self, name, back):
        if name is None:
            rgba = self.defaults["FaceBackColor" if back else "FaceFrontColor"]
            return {"rgba8": rgba, "opacity": rgba[3] / 255}
        return self.records[name]

    def uv_scale(self, name):
        if name is None:
            return (1, 1)
        texture = self.records[name].get("base_color_texture")
        return texture["su_s_t_scale"] if texture else (1, 1)

    def group(self, name, back):
        key = (name, bool(back and name is None))
        if key in self.groups:
            return self.groups[key]
        record = self.record(name, back)
        label = name if name is not None else ("Default Back" if back else "Default Front")
        shader = self.own(bpy.data.node_groups.new("SKP Paint | " + label, "ShaderNodeTree"))
        shader.interface.new_socket(name="UV", in_out="INPUT", socket_type="NodeSocketVector")
        shader.interface.new_socket(name="Surface", in_out="OUTPUT", socket_type="NodeSocketShader")
        nodes, link = shader.nodes, shader.links.new
        inp = nodes.new("NodeGroupInput")
        inp.location = (-550, 40)
        out = nodes.new("NodeGroupOutput")
        out.location = (300, 40)
        bsdf = nodes.new("ShaderNodeBsdfPrincipled")
        bsdf.location = (0, 40)
        bsdf.inputs["Base Color"].default_value = linear_color(record["rgba8"])
        opacity = record["opacity"]
        bsdf.inputs["Alpha"].default_value = opacity
        # Classic SKP paint has no authored roughness/metallic parameters.
        bsdf.inputs["Roughness"].default_value = 0.6
        link(bsdf.outputs[0], out.inputs["Surface"])
        texture = record.get("base_color_texture")
        if texture:
            path = self.directory / texture["file"]
            if not path.is_file():
                raise FileNotFoundError(path)
            if path not in self.images:
                img = self.own(bpy.data.images.load(str(path), check_existing=False))
                img.name = "SKP | " + label
                img.pack()
                img["skp_texture_sha256"] = texture["sha256"]
                self.images[path] = img
            tex = nodes.new("ShaderNodeTexImage")
            tex.image = self.images[path]
            tex.location = (-330, 60)
            link(inp.outputs["UV"], tex.inputs["Vector"])
            link(tex.outputs["Color"], bsdf.inputs["Base Color"])
            if texture["use_alpha_channel"]:
                multiply = nodes.new("ShaderNodeMath")
                multiply.operation = "MULTIPLY"
                multiply.location = (-160, -200)
                multiply.inputs[1].default_value = opacity
                link(tex.outputs["Alpha"], multiply.inputs[0])
                link(multiply.outputs[0], bsdf.inputs["Alpha"])
        self.groups[key] = shader
        return shader

    def material(self, front, back):
        key = (front, back)
        if key in self.slots:
            return self.slots[key]
        front_label = front or "Default Front"
        back_label = back or "Default Back"
        label = front_label if front == back and front else front_label + " / " + back_label
        mat = self.own(bpy.data.materials.new("SKP | " + label))
        mat["skp_front_material"] = front or ""
        mat["skp_back_material"] = back or ""
        if front == back and front:
            mat["skp_material_pid"] = str(self.records[front]["persistent_id"])
            mat["skp_paint_type"] = self.records[front]["type"]
        mat.diffuse_color = linear_color(self.record(front, False)["rgba8"])
        mat.use_nodes = True
        nodes, link = mat.node_tree.nodes, mat.node_tree.links.new
        nodes.clear()
        geometry = nodes.new("ShaderNodeNewGeometry")
        geometry.location = (-450, 230)
        mix = nodes.new("ShaderNodeMixShader")
        mix.location = (100, 100)
        link(geometry.outputs["Backfacing"], mix.inputs[0])
        for index, (side, paint) in enumerate((("Front", front), ("Back", back))):
            layer = nodes.new("ShaderNodeUVMap")
            layer.uv_map = "SketchUp " + side
            layer.location = (-450, 70 - 200 * index)
            node = nodes.new("ShaderNodeGroup")
            node.node_tree = self.group(paint, index == 1)
            node.label = side + " · " + (paint or "Default")
            node.location = (-140, 100 - 200 * index)
            link(layer.outputs["UV"], node.inputs["UV"])
            link(node.outputs["Surface"], mix.inputs[index + 1])
        output = nodes.new("ShaderNodeOutputMaterial")
        output.location = (350, 100)
        link(mix.outputs[0], output.inputs["Surface"])
        self.slots[key] = mat
        return mat


def native_hidden(entity):
    return bool(entity.get("hidden", False) or not entity.get("layer_visible", True))


def attr_int(mesh, name, domain, values):
    attribute = mesh.attributes.new(name, "INT", domain)
    attribute.data.foreach_set("value", array("i", values))


def build_mesh(def_key, definition, hidden, inherited, palette, own):
    vertices, triangles, loose = [], [], []
    materials, layers = {}, {}
    weld = {}
    uv_front, uv_back = array("f"), array("f")
    normals, source_ids, slots, tags = [], [], [], []
    native_front_ids, native_back_ids = [], []
    edge_meta = []

    def vertex(xyz):
        coord = tuple(xyz)
        if coord not in weld:
            weld[coord] = len(vertices)
            vertices.append(tuple(value * INCH for value in coord))
        return weld[coord]

    def layer_id(entity):
        label = entity.get("layer", "")
        return layers.setdefault(label, len(layers))

    for face in definition["faces"]:
        if native_hidden(face) != hidden:
            continue
        front, back = face.get("material"), face.get("back_material")
        pair = (front or inherited, back or inherited)
        slot = materials.setdefault(pair, len(materials))
        front_scale = palette.uv_scale(inherited) if not front else (1, 1)
        back_scale = palette.uv_scale(inherited) if not back else (1, 1)
        front_pid = palette.records[front]["persistent_id"] if front else 0
        back_pid = palette.records[back]["persistent_id"] if back else 0
        face_vertices = [vertex(v) for v in face["vertices"]]
        front_uvs = face.get("uv", [])
        back_uvs = face.get("back_uv", [])
        vertex_normals = face.get("normals", [])
        tag = layer_id(face)
        for tri in face["triangles"]:
            triangles.append(tuple(face_vertices[i] for i in tri))
            source_ids.append(int(face["pid"]))
            slots.append(slot)
            tags.append(tag)
            native_front_ids.append(front_pid)
            native_back_ids.append(back_pid)
            for i in tri:
                u, v = front_uvs[i] if len(front_uvs) else (0, 0)
                uv_front.extend((u * front_scale[0], v * front_scale[1]))
                u, v = back_uvs[i] if len(back_uvs) else (0, 0)
                uv_back.extend((u * back_scale[0], v * back_scale[1]))
                normals.append(vertex_normals[i] if len(vertex_normals) else (0, 0, 0))
    for edge in definition["edges"]:
        if native_hidden(edge) != hidden:
            continue
        v1, v2 = (vertex(v) for v in edge["vertices"])
        if v1 != v2:
            loose.append((v1, v2))
            paint = edge.get("material")
            paint_id = palette.records[paint]["persistent_id"] if paint else 0
            edge_meta.append(((min(v1, v2), max(v1, v2)),
                              (int(edge["pid"]), layer_id(edge), paint_id)))
    if not triangles and not loose:
        return None
    name = definition["name"] or def_key
    mesh = own(bpy.data.meshes.new("SKP | " + name + (" | hidden" if hidden else "")))
    mesh.from_pydata(vertices, loose, triangles, shade_flat=False)
    mesh.update()
    for pair in materials:
        mesh.materials.append(palette.material(*pair))
    if triangles:
        mesh.polygons.foreach_set("material_index", array("i", slots))
        mesh.polygons.foreach_set("use_smooth", [True] * len(triangles))
        for label, data in (("SketchUp Front", uv_front), ("SketchUp Back", uv_back)):
            uv = mesh.uv_layers.new(name=label, do_init=False)
            uv.uv.foreach_set("vector", data)
        mesh.uv_layers.active_index = 0
        mesh.uv_layers[0].active_render = True
        mesh.normals_split_custom_set(normals)
        attr_int(mesh, "skp_face_pid", "FACE", source_ids)
        attr_int(mesh, "skp_layer_index", "FACE", tags)
        attr_int(mesh, "skp_front_paint_pid", "FACE", native_front_ids)
        attr_int(mesh, "skp_back_paint_pid", "FACE", native_back_ids)
    if edge_meta:
        by_vertices = dict(edge_meta)
        edge_ids = []
        edge_tags = []
        edge_paints = []
        for edge in mesh.edges:
            info = by_vertices.get(tuple(sorted(edge.vertices)), (0, -1, 0))
            edge_ids.append(info[0])
            edge_tags.append(info[1])
            edge_paints.append(info[2])
        attr_int(mesh, "skp_edge_pid", "EDGE", edge_ids)
        attr_int(mesh, "skp_edge_layer_index", "EDGE", edge_tags)
        attr_int(mesh, "skp_edge_paint_pid", "EDGE", edge_paints)
    mesh["skp_layers"] = json.dumps(list(layers), ensure_ascii=False)
    mesh["skp_definition"] = def_key
    return mesh


def validate_source(data, registry, directory):
    meta = data.get("metadata", {})
    if meta.get("schema_version", 1) != 1 or data.get("units") != "inches":
        raise ValueError("Unsupported SketchUp geometry schema version or units")
    source_hash = meta.get("source_sha256", "")
    if not isinstance(source_hash, str) or not re.fullmatch("[0-9a-fA-F]{64}", source_hash):
        raise ValueError("Geometry metadata is missing a valid source SHA-256")
    if source_hash.lower() != str(registry.get("source_sha256")).lower():
        raise ValueError("Geometry and material registry refer to different source SHA-256 digests")
    defaults = registry.get("defaults", {})
    if any(len(defaults.get(side, ())) != 4 for side in ("FaceFrontColor", "FaceBackColor")):
        raise ValueError("Invalid default front or back color in the material registry")
    records = registry.get("materials")
    if not isinstance(records, dict):
        raise ValueError("Missing material registry")
    names = set()
    for key, record in records.items():
        name = record["name"]
        if not name or name in names or str(record["persistent_id"]) != key:
            raise ValueError(f"Duplicate name or invalid material identity at {key}")
        names.add(name)
        if record.get("workflow") != "classic":
            raise ValueError(f"Unsupported material workflow in {name!r}")
        texture = record.get("base_color_texture")
        if texture:
            path = (directory / texture["file"]).resolve()
            if not path.is_relative_to(directory) or not path.is_file():
                raise ValueError(f"Texture path is missing or outside the material directory: {name!r}")
            with path.open("rb") as stream:
                actual = hashlib.file_digest(stream, "sha256").hexdigest()
            if actual != str(texture.get("sha256")).lower():
                raise ValueError(f"Exported texture digest mismatch: {name!r}")
    defs = data.get("definitions")
    if not isinstance(defs, dict) or data.get("root", "root") not in defs:
        raise ValueError("Geometry lacks a root definition")
    for key, definition in defs.items():
        if any(not isinstance(definition.get(field), list) for field in ("faces", "edges", "instances")):
            raise ValueError(f"Incomplete geometry arrays in definition {key!r}")
        for inst in definition["instances"]:
            if inst.get("definition") not in defs or len(inst.get("matrix", ())) != 16:
                raise ValueError(f"Invalid placed definition or transform in {key!r}")
        for kind in ("instances", "edges", "faces"):
            for entity in definition[kind]:
                for paint in (entity.get("material"), entity.get("back_material")):
                    if paint is not None and paint not in names:
                        raise ValueError(f"Missing material {paint!r} in definition {key!r}")


def import_source(geometry_path, materials_path, parent_collection, *, root_matrix=None,
                  route=None, route_path=None):
    """Import into an existing collection. Lengths are converted to Blender metres.

    route(instance) can assign direct root children. route_path(instance, pid_tuple)
    may override the inherited collection at any level. A None return inherits it.
    Both callbacks should only return collection choices. If the import raises an
    exception, datablocks created by this importer are unlinked and removed.
    """
    path = Path(geometry_path)
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8") as stream:
        data = json.load(stream)
    material_path = Path(materials_path).resolve()
    registry = json.loads(material_path.read_text(encoding="utf-8-sig"))
    validate_source(data, registry, material_path.parent)
    created = []

    def own(block):
        created.append(block)
        return block

    try:
        palette = Palette(registry, material_path.parent, own)
        return place_source(data, palette, parent_collection, root_matrix, route, route_path, own)
    except BaseException:
        if created:
            bpy.data.batch_remove(ids=created)
        raise


def place_source(data, palette, parent_collection, root_matrix, route, route_path, own):
    defs = data["definitions"]
    root_key = data.get("root", "root")
    meshes = {}
    counts = Counter()
    root_objects = {}
    objects_by_path = {}

    def get_mesh(def_key, hidden, inherited):
        key = (def_key, hidden, inherited)
        if key not in meshes:
            meshes[key] = build_mesh(def_key, defs[def_key], hidden, inherited, palette, own)
        return meshes[key]

    def place(def_key, parent, collection, instance, ids, hidden_parent, paint_parent):
        source = defs[def_key]
        hidden = native_hidden(instance) or hidden_parent
        paint = instance.get("material") or paint_parent
        name = instance.get("name") or source["name"] or instance.get("kind", "Geometry")
        mesh = get_mesh(def_key, False, paint)
        obj = own(bpy.data.objects.new("SKP | " + name, mesh))
        collection.objects.link(obj)
        if mesh is None:
            obj.empty_display_type = "PLAIN_AXES"
            obj.empty_display_size = .10
        local = local_matrix(instance["matrix"]) if instance.get("matrix") else Matrix.Identity(4)
        if parent:
            obj.parent = parent
        else:
            local = root_matrix if root_matrix is not None else Matrix.Identity(4)
        # Blender decomposes an object's basis into TRS. Keep the residual for
        # native transforms containing shear in the parent inverse matrix.
        obj.matrix_basis = local
        if parent and max(abs(local[r][c] - obj.matrix_basis[r][c])
                          for r in range(4) for c in range(4)) > 1e-5:
            obj.matrix_parent_inverse = local @ obj.matrix_basis.inverted_safe()
        obj.hide_viewport = hidden
        obj.hide_render = hidden
        obj["skp_pid"] = str(instance.get("pid", root_key))
        obj["skp_definition"] = def_key
        obj["skp_definition_name"] = source["name"]
        obj["skp_kind"] = instance.get("kind", "model")
        obj["skp_name"] = instance.get("name") or ""
        obj["skp_layer"] = instance.get("layer", "")
        obj["skp_source_hidden"] = bool(hidden)
        obj["skp_paint"] = paint or ""
        obj["skp_direct_paint"] = instance.get("material") or ""
        obj["skp_path"] = "/".join(ids) or "root"
        objects_by_path[obj["skp_path"]] = obj
        if len(ids) == 1:
            root_objects[ids[0]] = obj
        counts["instances" if ids else "root"] += 1
        if mesh:
            counts["placed_triangles"] += len(mesh.polygons)
        hidden_mesh = get_mesh(def_key, True, paint)
        if hidden_mesh:
            child = own(bpy.data.objects.new("SKP | " + name + " | hidden faces and edges", hidden_mesh))
            collection.objects.link(child)
            child.parent = obj
            child.hide_viewport = True
            child.hide_render = True
            for prop in obj.keys():
                child[prop] = obj[prop]
            child["skp_kind"] = "hidden_geometry"
            child["skp_source_hidden"] = True
            counts["hidden_mesh_objects"] += 1
            counts["placed_triangles"] += len(hidden_mesh.polygons)
        for child in source["instances"]:
            child_ids = ids + (str(child["pid"]),)
            branch_collection = collection
            if not ids and route:
                branch_collection = route(child) or branch_collection
            if route_path:
                branch_collection = route_path(child, child_ids) or branch_collection
            place(child["definition"], obj, branch_collection, child, child_ids, hidden, paint)
        return obj

    root = place(root_key, None, parent_collection, {}, (), False, None)
    counts["meshes"] = sum(mesh is not None for mesh in meshes.values())
    counts["source_paints"] = len(palette.records)
    counts["blender_materials"] = len(palette.slots)
    counts["packed_texture_images"] = len(palette.images)
    return {"root": root, "root_objects": root_objects, "objects_by_path": objects_by_path,
            "counts": dict(counts)}
