"""Read a SketchUp file into an editable mesh, occurrence inventory, and Classic materials."""
import argparse
import ctypes as C
from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import time
import uuid


def retry_sharing(operation, *args):
    for delay in (0, 0.2, 0.5, 1.0, 2.0):
        if delay:
            time.sleep(delay)
        try:
            return operation(*args)
        except PermissionError:
            if delay == 2.0:
                raise


@contextmanager
def stage_in(parent):
    directory = parent / (".skp-extract-" + uuid.uuid4().hex)
    directory.mkdir()
    try:
        yield directory
    finally:
        if directory.exists():
            if directory.is_symlink() or directory.resolve().parent != parent.resolve():
                raise RuntimeError(f"Refusing to clean a redirected staging directory: {directory}")
            retry_sharing(shutil.rmtree, directory)


def digest(path):
    with path.open("rb") as handle:
        return hashlib.file_digest(handle, "sha256").hexdigest()


def version_tuple(executable):
    version_api = C.windll.version
    filename = C.c_wchar_p(str(executable))
    size = version_api.GetFileVersionInfoSizeW(filename, None)
    if not size:
        raise OSError(f"Could not read version resource from {executable}")
    block = C.create_string_buffer(size)
    if not version_api.GetFileVersionInfoW(filename, 0, size, block):
        raise OSError(f"Could not read version data from {executable}")
    translations = C.POINTER(C.c_ushort)()
    translation_size = C.c_uint()
    if version_api.VerQueryValueW(block, C.c_wchar_p(r"\VarFileInfo\Translation"),
                                  C.byref(translations), C.byref(translation_size)):
        for index in range(0, translation_size.value // 2, 2):
            locale = f"{translations[index]:04x}{translations[index + 1]:04x}"
            value, value_size = C.c_wchar_p(), C.c_uint()
            field = C.c_wchar_p(rf"\StringFileInfo\{locale}\ProductVersion")
            if version_api.VerQueryValueW(block, field, C.byref(value), C.byref(value_size)):
                match = re.match(r"\d+(?:\.\d+){1,3}", value.value or "")
                if match:
                    return tuple(map(int, match.group().split(".")))
    fixed = C.POINTER(C.c_uint32)()
    length = C.c_uint()
    if not version_api.VerQueryValueW(block, C.c_wchar_p("\\"), C.byref(fixed), C.byref(length)):
        raise OSError(f"Invalid version resource in {executable}")
    if length.value < 16 or fixed[0] != 0xFEEF04BD:
        raise ValueError(f"Missing fixed version information in {executable}")
    return fixed[2] >> 16, fixed[2] & 65535, fixed[3] >> 16, fixed[3] & 65535


def registered_installs():
    import winreg

    uninstall = r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall"
    for hive in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
        try:
            root = winreg.OpenKey(hive, uninstall, 0, winreg.KEY_READ | winreg.KEY_WOW64_64KEY)
        except FileNotFoundError:
            continue
        with root:
            for index in range(winreg.QueryInfoKey(root)[0]):
                try:
                    with winreg.OpenKey(root, winreg.EnumKey(root, index)) as item:
                        name = winreg.QueryValueEx(item, "DisplayName")[0]
                        if re.fullmatch(r"SketchUp 20\d\d", name):
                            yield Path(winreg.QueryValueEx(item, "InstallLocation")[0])
                except (FileNotFoundError, PermissionError):
                    continue


def select_install(explicit):
    candidates = [explicit] if explicit else list(registered_installs())
    if not explicit:
        candidates.extend((Path(os.environ.get("ProgramFiles", "C:/Program Files")) / "SketchUp").glob("SketchUp 20*"))
    available = []
    for base in candidates:
        for folder in (base, base / "SketchUp"):
            if (folder / "SketchUp.exe").is_file() and (folder / "SketchUpAPI.dll").is_file():
                available.append((version_tuple(folder / "SketchUp.exe"), folder.resolve()))
    if not available:
        raise FileNotFoundError("Cannot find an installed SketchUp desktop runtime. Supply --sketchup-dir.")
    return max(available, key=lambda pair: (pair[0], str(pair[1])))


def extract(source, destination, expected, install):
    from native_geometry import GeometryReader
    from native_materials import export_materials

    if os.name != "nt" or C.sizeof(C.c_void_p) != 8:
        raise RuntimeError("Use 64-bit Python on Windows with the installed SketchUp desktop runtime.")
    source = source.resolve(strict=True)
    destination = destination.resolve()
    if not source.is_file() or source.suffix.lower() != ".skp":
        raise ValueError("Input must be an existing .skp file.")
    if destination.exists():
        raise FileExistsError(f"Output already exists: {destination}. Supply a new directory.")
    if expected and not re.fullmatch("[a-fA-F0-9]{64}", expected):
        raise ValueError("--expected-sha256 requires exactly 64 hexadecimal characters.")
    source_hash = digest(source)
    if expected and expected.lower() != source_hash:
        raise ValueError(f"Input SHA-256 differs from the expected value. Actual SHA-256: {source_hash}")
    product_version, folder = select_install(install)
    api_path = folder / "SketchUpAPI.dll"
    destination.parent.mkdir(parents=True, exist_ok=True)
    with stage_in(destination.parent) as stage:
        with os.add_dll_directory(str(folder)):
            api = C.CDLL(str(api_path))
            geometry = GeometryReader(api, stage)
            api.SUInitialize.restype = None
            api.SUTerminate.restype = None
            api.SUGetAPIVersion.restype = None
            api.SUInitialize()
            model = C.c_void_p()
            try:
                status = C.c_int()
                geometry.check("SUModelCreateFromFileWithStatus", C.byref(model),
                               str(source).encode("utf-8"), C.byref(status))
                if status.value != 0:
                    raise ValueError(f"The native runtime reported partial/newer model load status {status.value}.")
                major, minor = C.c_size_t(), C.c_size_t()
                api.SUGetAPIVersion(C.byref(major), C.byref(minor))
                model_version = [C.c_int() for _ in range(3)]
                geometry.check("SUModelGetVersion", model, *(C.byref(v) for v in model_version))
                identity = {
                    "schema_version": 1,
                    "source": str(source),
                    "source_sha256": source_hash,
                    "bytes": source.stat().st_size,
                    "model_version": [v.value for v in model_version],
                    "title": geometry.string("SUModelGetTitle", model),
                    "guid": geometry.string("SUModelGetGuid", model),
                    "inspected_utc": datetime.now(timezone.utc).isoformat(),
                    "api": str(api_path),
                    "api_version": [major.value, minor.value],
                    "app_version": ".".join(map(str, product_version)),
                }
                geometry_counts = geometry.export(model, identity)
                material_dir = stage / "materials"
                material_dir.mkdir()
                material_counts = export_materials(api, model, material_dir, source_hash)
                with (material_dir / "materials.json").open(encoding="utf-8") as handle:
                    listed = {record["name"] for record in json.load(handle)["materials"].values()}
                missing = set(geometry.materials.values()) - listed
                if missing:
                    raise ValueError(f"Applied material names missing from registry: {sorted(missing)}")
            finally:
                try:
                    if model:
                        geometry.check("SUModelRelease", C.byref(model))
                finally:
                    api.SUTerminate()
        if digest(source) != source_hash:
            raise ValueError("Input file changed during extraction.")
        manifest = {p.relative_to(stage).as_posix(): digest(p) for p in sorted(stage.rglob("*")) if p.is_file()}
        summary = {**identity, "geometry": geometry_counts, "materials": material_counts, "files_sha256": manifest}
        (stage / "extraction_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
        retry_sharing(stage.rename, destination)
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="exact .skp input path")
    parser.add_argument("output", type=Path, help="new destination directory")
    parser.add_argument("--sketchup-dir", type=Path, help="SketchUp install root or directory containing SketchUp.exe")
    parser.add_argument("--expected-sha256", help="require a known source SHA-256")
    args = parser.parse_args()
    try:
        result = extract(args.source, args.output, args.expected_sha256, args.sketchup_dir)
    except (OSError, RuntimeError, ValueError, AttributeError, ImportError) as error:
        parser.exit(1, f"Extraction failed: {error}\n")
    print(json.dumps({k: result[k] for k in ("source_sha256", "app_version", "api_version", "geometry", "materials")}, indent=2))


if __name__ == "__main__":
    main()
