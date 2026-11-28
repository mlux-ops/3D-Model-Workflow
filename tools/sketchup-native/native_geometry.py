"""Geometry transfer through the installed SketchUp C API. Positions are in inches."""
import ctypes as C
import gzip
import itertools
import json
import math
from collections import Counter

import numpy as np

Ref, Size, Point = C.c_void_p, C.c_size_t, C.c_double * 3
P = C.byref


class GeometryReader:
    def __init__(self, api, output):
        self.api = api
        self.output = output
        self.definitions = {}
        self.entities = {}
        self.layers = {}
        self.materials = {}

    def export(self, model, metadata):
        self.catalogue(self.get("SUModelGetEntities", model), "root", "SketchUp model")
        instances = self.occurrences()
        inventory = {
            "metadata": metadata,
            "units": "inches",
            "bounds": self.definitions["root"]["bounds"],
            "definitions": {key: {k: v for k, v in d.items() if k in ("name", "counts", "bounds")}
                            for key, d in self.definitions.items()},
            "occurrences": instances,
        }
        with (self.output / "occurrences.json").open("w", encoding="utf-8") as handle:
            json.dump(inventory, handle, ensure_ascii=False, allow_nan=False)
        omitted = Counter()
        for definition in self.definitions.values():
            for key in ("GuideLines", "GuidePoints", "Dimensions", "Texts", "SectionPlanes"):
                omitted[key] += definition["counts"][key]
        return {**self.geometry(metadata), "definitions_including_root": len(self.definitions),
                "occurrences": len(instances), "presentation_entities_count_only": dict(omitted)}

    def check(self, fn, *args):
        result = getattr(self.api, fn)(*args)
        if result:
            raise RuntimeError(f"{fn} returned {result}")


    def get(self, fn, handle, dtype=Ref, *args):
        value = dtype()
        self.check(fn, handle, *args, P(value))
        return value


    def optional_ref(self, fn, handle):
        value = Ref()
        result = getattr(self.api, fn)(handle, P(value))
        if result == 9:
            return None
        if result:
            raise RuntimeError(f"{fn} returned {result}")
        return value if value else None


    def string(self, fn, handle):
        value = Ref()
        self.check("SUStringCreate", P(value))
        try:
            self.check(fn, handle, P(value))
            length = self.get("SUStringGetUTF8Length", value, Size)
            buffer = C.create_string_buffer(length.value + 1)
            self.check("SUStringGetUTF8", value, Size(len(buffer)), buffer, P(length))
            return buffer.value.decode("utf-8")
        finally:
            self.check("SUStringRelease", P(value))


    def count(self, ent, kind, *args):
        return self.get("SUEntitiesGetNum" + kind, ent, Size, *args).value


    def children(self, ent, kind, *args):
        n = self.count(ent, kind, *args)
        if n == 0:
            return []
        array, actual = (Ref * n)(), Size()
        self.check("SUEntitiesGet" + kind, ent, *args, Size(n), array, P(actual))
        if actual.value != n:
            raise ValueError(f"Expected {n} items but the native API returned {actual.value}")
        return [Ref(x) for x in array]


    def pid(self, handle):
        return self.get("SUEntityGetPersistentID", handle, C.c_longlong).value


    def mat(self, fn, handle):
        material = self.optional_ref(fn, handle)
        if material is None:
            return None
        if material.value not in self.materials:
            self.materials[material.value] = self.string("SUMaterialGetName", material)
        return self.materials[material.value]


    def drawing(self, handle):
        layer = self.get("SUDrawingElementGetLayer", handle)
        if layer.value not in self.layers:
            visible = self.get("SULayerGetVisibility", layer, C.c_bool).value
            folder = self.optional_ref("SULayerGetParentLayerFolder", layer)
            while folder:
                visible &= self.get("SULayerFolderGetVisibility", folder, C.c_bool).value
                folder = self.optional_ref("SULayerFolderGetParentLayerFolder", folder)
            self.layers[layer.value] = self.string("SULayerGetName", layer), bool(visible)
        layer_name, visible = self.layers[layer.value]
        return dict(pid=self.pid(handle), hidden=self.get("SUDrawingElementGetHidden", handle, C.c_bool).value,
                    layer=layer_name, layer_visible=visible)


    def bounds(self, ent):
        bbox = (Point * 2)()
        self.check("SUEntitiesGetBoundingBox", ent, P(bbox))
        return [list(p) for p in bbox] if bbox[0][0] <= bbox[1][0] else None


    def catalogue(self, ent, key, name):
        self.entities[key] = ent
        result = self.definitions[key] = dict(name=name, instances=[], faces=[], edges=[], bounds=self.bounds(ent))
        result["counts"] = {k:self.count(ent,k) for k in ("Faces","Groups","Instances","Images","GuideLines","GuidePoints","Dimensions","Texts","SectionPlanes","Polyline3ds")}
        lights = self.count(ent, "Lights") if hasattr(self.api, "SUEntitiesGetNumLights") else 0
        if lights or result["counts"]["Images"] or result["counts"]["Polyline3ds"]:
            raise ValueError(f"Definition {name} ({key}) has unsupported objects: {lights} lights, "
                             f"{result['counts']['Images']} images, {result['counts']['Polyline3ds']} 3D polylines")
        result["counts"]["Edges"] = self.count(ent, "Edges", C.c_bool(False))
        for kind, prefix in (("Groups","SUGroup"),("Instances","SUComponentInstance")):
            for ref in self.children(ent, kind):
                definition = self.get(prefix+"GetDefinition", ref)
                dkey = str(self.pid(definition))
                instance = self.drawing(ref)
                matrix = (C.c_double*16)()
                self.check(prefix+"GetTransform", ref, P(matrix))
                instance.update(kind="group" if kind=="Groups" else "component",
                                name=self.string(prefix+"GetName",ref), definition=dkey, matrix=list(matrix),
                                material=self.mat("SUDrawingElementGetMaterial",ref))
                result["instances"].append(instance)
                if dkey not in self.definitions:
                    self.catalogue(self.get("SUComponentDefinitionGetEntities",definition),dkey,self.string("SUComponentDefinitionGetName",definition))


    def occurrences(self):
        output=[]
        def walk(key, parent_world, parent_path, parent_visible, ancestors):
            if key in ancestors:
                raise ValueError(f"Recursive component definition at persistent-ID path {parent_path}")
            for i in self.definitions[key]["instances"]:
                definition=self.definitions[i["definition"]]
                world=parent_world @ np.array(i["matrix"]).reshape((4,4),order="F")
                if not np.isfinite(world).all() or world[3, 3] == 0:
                    raise ValueError(f"Invalid transform at instance {i['pid']}")
                box=definition["bounds"]
                if box:
                    corners=np.array([(*p,1) for p in itertools.product(*zip(*box))])
                    positions=world @ corners.T
                    if np.any(positions[3,:] == 0):
                        raise ValueError(f"An infinite bound was returned for instance {i['pid']}")
                    positions=(positions[:3,:]/positions[3,:]).T
                    wbox=[positions.min(axis=0).tolist(),positions.max(axis=0).tolist()]
                else:
                    wbox=None
                path=[*parent_path,i["pid"]]
                visible=parent_visible and i["layer_visible"] and not i["hidden"]
                output.append({**{k:v for k,v in i.items() if k!="matrix"},"path":path,"definition_name":definition["name"],"bounds":wbox,"visible":visible,"direct_faces":definition["counts"]["Faces"]})
                walk(i["definition"],world,path,visible,ancestors | {key})
        walk("root",np.eye(4),[],True,set())
        return output


    def mesh_array(self, mesh, field, dtype, n):
        if not n:
            return []
        actual, values = Size(), (dtype*n)()
        self.check("SUMeshHelperGet"+field, mesh, Size(n), values, P(actual))
        if actual.value != n:
            raise ValueError(f"Expected {n} items but the native API returned {actual.value}")
        return list(values)


    def uv_values(self, mesh, field, n):
        output=[]
        for s,t,q in self.mesh_array(mesh,field,Point,n):
            if not q or not all(math.isfinite(v) for v in (s,t,q)):
                raise ValueError(f"Invalid {field} homogeneous coordinate {(s,t,q)}")
            output.append([s/q,t/q])
        return output


    def face_data(self, face):
        item=self.drawing(face)
        item.update(material=self.mat("SUFaceGetFrontMaterial",face),back_material=self.mat("SUFaceGetBackMaterial",face))
        for side in ("Front", "Back"):
            affine = C.c_bool()
            status = getattr(self.api, "SUFaceIs"+side+"MaterialAffine")(face, P(affine))
            if status == 0 and not affine.value:
                raise ValueError(f"Face {item['pid']} has unsupported projective {side.lower()} texture coordinates")
            if status not in (0, 9):
                raise RuntimeError(f"Cannot inspect {side.lower()} texture mapping on face {item['pid']}: {status}")
        mesh=Ref()
        self.check("SUMeshHelperCreate",P(mesh),face)
        try:
            n=self.get("SUMeshHelperGetNumVertices",mesh,Size).value
            t=self.get("SUMeshHelperGetNumTriangles",mesh,Size).value
            indices=self.mesh_array(mesh,"VertexIndices",Size,t*3)
            if not t or not n or any(idx >= n for idx in indices):
                raise ValueError(f"Face {item['pid']} returned an incomplete native mesh")
            item.update(vertices=[list(p) for p in self.mesh_array(mesh,"Vertices",Point,n)],
                        normals=[list(p) for p in self.mesh_array(mesh,"Normals",Point,n)],
                        triangles=[indices[x:x+3] for x in range(0,len(indices),3)],
                        uv=self.uv_values(mesh,"FrontSTQCoords",n),back_uv=self.uv_values(mesh,"BackSTQCoords",n))
            return item
        finally:
            self.check("SUMeshHelperRelease",P(mesh))


    def edge_data(self, edge):
        item=self.drawing(edge)
        verts=[]
        for end in ("Start","End"):
            vertex=self.get("SUEdgeGet"+end+"Vertex",edge)
            position=self.get("SUVertexGetPosition",vertex,Point)
            verts.append(list(position))
        item.update(vertices=verts, material=self.mat("SUDrawingElementGetMaterial",edge))
        return item


    def geometry(self, metadata):
        stats=Counter()
        partial=self.output/"geometry.partial.gz"
        with gzip.open(partial,"wt",encoding="utf-8",compresslevel=2) as output:
            header=json.dumps(dict(units="inches",root="root",metadata=metadata),ensure_ascii=False)
            output.write(header[:-1]+',"definitions":{')
            for idx,(key,entity) in enumerate(self.entities.items()):
                record=dict(self.definitions[key])
                record["faces"]=[self.face_data(f) for f in self.children(entity,"Faces")]
                record["edges"]=[self.edge_data(e) for e in self.children(entity,"Edges",C.c_bool(False)) if not self.get("SUEdgeGetNumFaces",e,Size).value]
                stats["faces"]+=len(record["faces"])
                stats["triangles"]+=sum(len(f["triangles"]) for f in record["faces"])
                stats["loose_edges"]+=len(record["edges"])
                stats["faces_without_triangles"]+=sum(not f["triangles"] for f in record["faces"])
                stats["nonunit_matrix_w"]+=sum(i["matrix"][15]!=1 for i in record["instances"])
                if idx:
                    output.write(",")
                output.write(json.dumps(key)+":"+json.dumps(record,separators=(",",":"),ensure_ascii=False,allow_nan=False))
                if idx%200==0:
                    print("Geometry",idx+1,"/",len(self.entities),dict(stats),flush=True)
            output.write("}}")
        partial.replace(self.output/"geometry.json.gz")
        return dict(stats)

