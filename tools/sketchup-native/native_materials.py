"""Export Classic materials and embedded textures from an initialized SketchUp C API model."""

import ctypes
import hashlib
import json
import math
from pathlib import Path
import struct
from uuid import uuid4
import zlib


Ref = ctypes.c_void_p
Size = ctypes.c_size_t
Int = ctypes.c_int
Double = ctypes.c_double
Bool = ctypes.c_bool
Ptr = ctypes.POINTER
out = ctypes.byref
MATERIAL_TYPES = {0: "colored", 1: "textured", 2: "colorized_texture"}


def _verify_png(path, expected_size):
    """Validate the signature, chunks, pixel dimensions and compressed pixel stream."""
    data = path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"Invalid PNG signature in {path.name}")
    offset = 8
    compressed = bytearray()
    finished = False
    image_rows = []
    while offset + 12 <= len(data):
        length, tag = struct.unpack_from(">I4s", data, offset)
        start = offset + 8
        end = start + length
        if end + 4 > len(data):
            raise ValueError(f"Truncated PNG chunk in {path.name}")
        payload = data[start:end]
        crc, = struct.unpack_from(">I", data, end)
        if zlib.crc32(payload, zlib.crc32(tag)) != crc:
            raise ValueError(f"Invalid PNG chunk checksum in {path.name}")
        if offset == 8:
            if tag != b"IHDR" or length != 13:
                raise ValueError(f"Invalid PNG header in {path.name}")
            width, height, depth, color_type, compression, filtering, interlace = struct.unpack(">IIBBBBB", payload)
            size = (width, height)
            if size != expected_size or min(size) == 0:
                raise ValueError(f"Texture size mismatch for {path.name}: {size} vs {expected_size}")
            channels_and_depths = {
                0: (1, (1, 2, 4, 8, 16)), 2: (3, (8, 16)), 3: (1, (1, 2, 4, 8)),
                4: (2, (8, 16)), 6: (4, (8, 16)),
            }
            channels, depths = channels_and_depths.get(color_type, (0, ()))
            if depth not in depths or compression or filtering or interlace not in (0, 1):
                raise ValueError(f"Invalid PNG pixel format in {path.name}")
            # The seven Adam7 passes each have their own filter-prefixed rows.
            passes = ((0, 0, 8, 8), (4, 0, 8, 8), (0, 4, 4, 8), (2, 0, 4, 4),
                      (0, 2, 2, 4), (1, 0, 2, 2), (0, 1, 1, 2)) if interlace else ((0, 0, 1, 1),)
            for x0, y0, dx, dy in passes:
                columns = max(0, (width - x0 + dx - 1) // dx)
                rows = max(0, (height - y0 + dy - 1) // dy)
                if columns and rows:
                    row_bytes = 1 + (columns * channels * depth + 7) // 8
                    image_rows.append((rows, row_bytes))
        if tag == b"IDAT":
            compressed.extend(payload)
        offset = end + 4
        if tag == b"IEND":
            finished = length == 0 and offset == len(data)
            break
    if not finished or not compressed:
        raise ValueError(f"Missing PNG data in {path.name}")
    stream = zlib.decompressobj()
    expected_bytes = sum(rows * row_bytes for rows, row_bytes in image_rows)
    pixels = stream.decompress(compressed, expected_bytes + 1)
    if len(pixels) != expected_bytes or not stream.eof or stream.unused_data:
        raise ValueError(f"Invalid compressed texture data in {path.name}")
    position = 0
    for rows, row_bytes in image_rows:
        end = position + rows * row_bytes
        if any(value > 4 for value in pixels[position:end:row_bytes]):
            raise ValueError(f"Invalid PNG row filter in {path.name}")
        position = end
    return hashlib.sha256(data).hexdigest()


class _MaterialReader:
    def __init__(self, api, directory):
        self.api = api
        self.directory = directory
        self.functions = {}

    def function(self, name, *types, result=Int):
        # Indexing resolves a private ctypes function wrapper without mutating
        # another exporter operating on the caller's DLL handle.
        if name not in self.functions:
            function = self.api[name]
            function.argtypes = list(types)
            function.restype = result
            self.functions[name] = function
        return self.functions[name]

    def call(self, name, types, *args):
        code = self.function(name, *types)(*args)
        if code:
            raise RuntimeError(f"{name} returned SUResult {code}")

    def scalar(self, handle, name, type_):
        value = type_()
        self.call(name, (Ref, Ptr(type_)), handle, out(value))
        return value.value

    def string(self, handle, name):
        value = Ref()
        self.call("SUStringCreate", (Ptr(Ref),), out(value))
        try:
            self.call(name, (Ref, Ptr(Ref)), handle, out(value))
            length = self.scalar(value, "SUStringGetUTF8Length", Size)
            buffer = ctypes.create_string_buffer(length + 1)
            copied = Size()
            self.call("SUStringGetUTF8", (Ref, Size, Ref, Ptr(Size)),
                      value, len(buffer), buffer, out(copied))
            return buffer.value.decode("utf-8")
        finally:
            self.call("SUStringRelease", (Ptr(Ref),), out(value))

    def color(self, handle, name):
        rgba = (ctypes.c_ubyte * 4)()
        self.call(name, (Ref, Ref), handle, rgba)
        return list(rgba)

    def texture(self, material, persistent_id):
        handle = Ref()
        self.call("SUMaterialGetTexture", (Ref, Ptr(Ref)), material, out(handle))
        if not handle:
            raise ValueError(f"Material {persistent_id} has an invalid texture handle")
        width, height = Size(), Size()
        s_scale, t_scale = Double(), Double()
        self.call("SUTextureGetDimensions", (Ref, Ptr(Size), Ptr(Size), Ptr(Double), Ptr(Double)),
                  handle, out(width), out(height), out(s_scale), out(t_scale))
        dimensions = (width.value, height.value)
        scale = [s_scale.value, t_scale.value]
        if min(dimensions) <= 0 or not all(math.isfinite(x) and x != 0.0 for x in scale):
            raise ValueError(f"Material {persistent_id} has invalid texture dimensions or UV scale")
        path = self.directory / f"{persistent_id}_base.png"
        # This native operation bakes the SketchUp colorization for tinted textures.
        self.call("SUTextureWriteToFile", (Ref, ctypes.c_char_p), handle, str(path).encode("utf-8"))
        digest = _verify_png(path, dimensions)
        return {
            "file": path.name,
            "original_filename": self.string(handle, "SUTextureGetFileName"),
            "pixel_size": list(dimensions),
            "su_s_t_scale": scale,
            "use_alpha_channel": self.scalar(handle, "SUTextureGetUseAlphaChannel", Bool),
            "sha256": digest,
        }

    def material(self, handle):
        if not handle:
            raise ValueError("Model material array contains a null material handle")
        entity = self.function("SUMaterialToEntity", Ref, result=Ref)(handle)
        pid = self.scalar(entity, "SUEntityGetPersistentID", ctypes.c_int64)
        name = self.string(handle, "SUMaterialGetName")
        if pid <= 0 or not name:
            raise ValueError(f"Material has an invalid identity ({pid}, {name!r})")
        kind = self.scalar(handle, "SUMaterialGetType", Int)
        if kind not in MATERIAL_TYPES:
            raise ValueError(f"Unsupported SketchUp material type {kind} for {name!r}")
        workflow = self.scalar(handle, "SUMaterialGetWorkflow", Int)
        if workflow:
            detail = "PBR metallic-roughness" if workflow == 1 else f"workflow {workflow}"
            raise ValueError(f"Unsupported SketchUp {detail} material {name!r}")
        opacity = self.scalar(handle, "SUMaterialGetOpacity", Double)
        if not 0 <= opacity <= 1:
            raise ValueError(f"Material {name!r} has invalid opacity {opacity}")
        return {
            "persistent_id": pid,
            "name": name,
            "type": MATERIAL_TYPES[kind],
            "workflow": "classic",
            "rgba8": self.color(handle, "SUMaterialGetColor"),
            "use_opacity": self.scalar(handle, "SUMaterialGetUseOpacity", Bool),
            "opacity": opacity,
            "base_color_texture": self.texture(handle, pid) if kind else None,
        }

    def registry(self, model, source_hash):
        count = self.scalar(model, "SUModelGetNumMaterials", Size)
        handles = (Ref * count)()
        retrieved = Size()
        if count:
            self.call("SUModelGetMaterials", (Ref, Size, Ptr(Ref), Ptr(Size)),
                      model, count, handles, out(retrieved))
        if retrieved.value != count:
            raise ValueError(f"Incomplete SketchUp material array: {retrieved.value} of {count}")
        materials = {}
        names = set()
        for handle in handles:
            record = self.material(handle)
            key = str(record["persistent_id"])
            if key in materials or record["name"] in names:
                raise ValueError(f"Duplicate SketchUp material ID or name: {key}, {record['name']!r}")
            materials[key] = record
            names.add(record["name"])
        options = Ref()
        self.call("SUModelGetRenderingOptions", (Ref, Ptr(Ref)), model, out(options))
        defaults = {}
        for name in ("FaceFrontColor", "FaceBackColor"):
            value = Ref()
            self.call("SUTypedValueCreate", (Ptr(Ref),), out(value))
            try:
                self.call("SURenderingOptionsGetValue", (Ref, ctypes.c_char_p, Ptr(Ref)),
                          options, name.encode("ascii"), out(value))
                defaults[name] = self.color(value, "SUTypedValueGetColor")
            finally:
                self.call("SUTypedValueRelease", (Ptr(Ref),), out(value))
        return {"source_sha256": source_hash, "defaults": defaults, "materials": materials}


def export_materials(api: ctypes.CDLL, model: ctypes.c_void_p, output: Path, source_sha256: str) -> dict:
    """Write the registry and verified textures; the caller owns the API lifecycle."""
    directory = Path(output).resolve(strict=True)
    if not directory.is_dir() or not model:
        raise ValueError("Material export requires an existing output directory and an open model")
    digest = source_sha256.lower()
    if len(digest) != 64 or any(char not in "0123456789abcdef" for char in digest):
        raise ValueError("source_sha256 must be a 64-character hexadecimal digest")
    # Inherit the destination directory ACL. Python 3.13+ restricts
    # TemporaryDirectory on Windows to the service token, which blocks some
    # managed desktop accounts and OneDrive providers from reading its files.
    staging = directory / f".sketchup-materials-{uuid4().hex}"
    staging.mkdir()
    try:
        registry = _MaterialReader(api, staging).registry(model, digest)
        index = staging / "materials.json"
        index.write_text(json.dumps(registry, ensure_ascii=False, indent=2), encoding="utf-8")
        records = registry["materials"].values()
        textures = [entry["base_color_texture"]["file"] for entry in records if entry["base_color_texture"]]
        files = [staging / name for name in textures] + [index]
        for item in files:
            target = directory / item.name
            if target.exists() and target.read_bytes() != item.read_bytes():
                raise FileExistsError(f"Destination already contains different data: {target}")
        for item in files:
            if not (directory / item.name).exists():
                item.replace(directory / item.name)
    finally:
        for item in staging.iterdir():
            item.unlink()
        staging.rmdir()
    counts = {"materials": len(records), "textures": len(textures)}
    counts.update({kind: sum(r["type"] == kind for r in records) for kind in MATERIAL_TYPES.values()})
    return counts
