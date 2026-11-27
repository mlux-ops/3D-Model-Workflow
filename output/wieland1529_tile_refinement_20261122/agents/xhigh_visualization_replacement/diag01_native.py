"""Isolated, narrowly authorized DIAG01 native build/readback/render for North Bath 3.

Blender 5.3 only. Build each derivative directly from immutable North r01.
Render-only camera and fill exist only in memory; never save during rendering.
"""
from __future__ import annotations

from datetime import datetime, timezone
from hashlib import sha256
from math import isclose
from pathlib import Path
import json
import runpy
import sys
import time
import traceback

import bpy
from mathutils import Matrix, Vector


OWN = Path(__file__).resolve().parent
TASK = OWN.parents[1]
REPO = OWN.parents[3]
SOURCE = REPO / 'output/wieland_bathroom_continuation_20261122/native/delivery/models/Wieland-North-Bathrooms-r01.blend'
BASELINE = TASK / 'agents/visualization/evidence/r01/North-native-baseline.json'
FIXTURES = TASK / 'agents/visualization/evidence/r01/fixture-locks.json'
MANIFEST = TASK / 'agents/visualization/evidence/r01/camera-parity-manifest.json'
SIGNATURES = REPO / 'output/wieland_bathroom_continuation_20261122/native/native_signatures.py'
DERIVATIVES = OWN / 'derivatives/DIAG01'
EVIDENCE = OWN / 'evidence/DIAG01'
RAW = OWN / 'renders/DIAG01/RAW_NOT_FOR_REVIEW'
SOURCE_SHA = '76c80339ba316fbb772648e6f8aad220afed7f2fe2957564362a09f10caa4f3d'
SOURCE_GEOM = '1ba570d3c5a57c14f99f087965ab2fec7c68dab21e12302837e97dc90d4e1be3'
SOURCE_MATERIALS = 'cb3852a42f0727000205ceebc47b4dda65574c468acc221c4001ac0655e8940e'
N3 = 'Generic_Models_Shower_-_Fully_Parametric_17830__1_1_Shower_-_Fully_Parametric_17830__1__2_3'
N3_DATA = 'SM_W1529_R_Generic_Models_Shower_-_Fully_Parametric_17830__1_1_Shower_-_Fully_Pa.002'
OLD = [
    'Interior finish study | Tones Emerald on visible shower liner',
    'Interior finish study | Tones Emerald on visible shower liner.001',
    'Interior finish study | Tones Emerald on visible shower liner.002',
]
ORPHANS = {
    'Tree_English_Oak_Forest_01_B', 'Tree_English_Oak_Forest_01_C',
    'Tree_Ginkgo_01_A', 'Tree_Ginkgo_01_B', 'Tree_Ginkgo_01_C',
    'Tree_Norway_Maple_Forest_01_A', 'Tree_Norway_Maple_Forest_01_B',
    'Tree_Norway_Maple_Forest_01_C', 'Tree_Silver_Birch_01_B',
}
WET = {'west': (4, (404, 405), (1., 0., 0.)),
       'back': (3, (406, 407), (0., 1., 0.)),
       'east': (5, (708, 709), (-1., 0., 0.))}
VARIANTS = {
    'EMERALD': ('CURRENT-Emerald', (63, 65, 34), '#3F4122'),
    'SAGE': ('R04A-Sage', (101, 123, 110), '#657B6E'),
    'CAPRI': ('R04B-Capri', (234, 229, 226), '#EAE5E2'),
}
EXPECTED_MANIFEST_SHA = 'fd1eff5d40dd17a291d9f5bdcd7156fd8e64393c1802b1988d404ceaa7ba4ca6'
EXPECTED_FIXTURE_SHA = '16d63cce18e50dc07bfba158326add098f24d8a8d06659f6d81c7e1bab5836ff'


def artifact_path(base: Path, name: str) -> Path:
    path = (base / name).resolve()
    if OWN.resolve() not in path.parents:
        raise AssertionError('Output outside replacement role: ' + str(path))
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        raise FileExistsError('Versioned output exists; refuse overwrite: ' + str(path))
    return path


def model_path(variant: str) -> Path:
    name, _, _ = VARIANTS[variant]
    return (DERIVATIVES / ('Wieland-North-N3-' + name + 'Wet3Planes-FLAT_COLOR-NONRELEASE-DIAG01-v001.blend')).resolve()


def sha(path: Path) -> str:
    h = sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(8 * 1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def require(condition, message):
    if not condition:
        raise AssertionError(message)


def load(path: Path):
    with path.open('r', encoding='utf-8-sig') as f:
        return json.load(f)


def write(name: str, report: dict):
    report['generated_utc'] = datetime.now(timezone.utc).isoformat()
    path = artifact_path(EVIDENCE, name)
    with path.open('x', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    print('DIAG01_RECEIPT=' + str(path), flush=True)
    return path


def object_data_states(sig):
    return sig['object_states']()


def rna_settings(item, scalar):
    result = {}
    for prop in item.bl_rna.properties:
        key = prop.identifier
        if key == 'rna_type' or prop.is_readonly or prop.type == 'COLLECTION':
            continue
        value = getattr(item, key)
        result[key] = ({'name': getattr(value, 'name', None),
                        'type': type(value).__name__} if value else None) if prop.type == 'POINTER' else scalar(value)
    return result


def linear_channel(c):
    normalized = c / 255.
    return normalized / 12.92 if normalized <= .04045 else ((normalized + .055) / 1.055) ** 2.4


def proxy_name(variant: str):
    return 'DIAG01 ONLY | NONRELEASE FLAT ' + VARIANTS[variant][0] + ' | photo color'


def digest_original_materials(sig, excluded):
    digest = sig['digest']
    graph = sig['graph']
    scalar = sig['scalar']
    return digest({
        'materials': [
            {'name': m.name, 'color': list(m.diffuse_color), 'graph': graph(m.node_tree),
             'properties': {k: scalar(m[k]) for k in m.keys()}}
            for m in sorted(bpy.data.materials, key=lambda m: m.name) if m.name != excluded
        ],
        'groups': [[n.name, graph(n)] for n in sorted(bpy.data.node_groups, key=lambda n: n.name)],
        'worlds': [[w.name, graph(w.node_tree)] for w in sorted(bpy.data.worlds, key=lambda w: w.name)],
    })


def check_wet_mesh(variant=None):
    scene = bpy.context.scene
    ob = scene.objects.get(N3)
    require(ob is not None and ob.type == 'MESH', 'Original shower host missing')
    require(ob.data.name == N3_DATA and ob.data.users == 1, 'Shower mesh identity/users drift')
    require(len(ob.data.polygons) == 949, 'Original polygon count changed')
    require(len(ob.material_slots) == 6, 'Original shower slots changed')
    require({404, 405}.isdisjoint({406, 407}) and {404, 405}.isdisjoint({708, 709})
            and {406, 407}.isdisjoint({708, 709}), 'Wet face sets overlap')
    require(len({404, 405, 406, 407, 708, 709}) == 6, 'Wet union not exactly six')
    all_source_mesh_mats = [m.name if m else None for m in ob.data.materials]
    for slot, old in ((3, OLD[0]), (4, OLD[1]), (5, OLD[2])):
        require(all_source_mesh_mats[slot] == old, 'Original wet mesh material datablock modified: ' + str(slot))
        expected_effective = proxy_name(variant) if variant else old
        require(ob.material_slots[slot].material.name == expected_effective,
                'Effective wet slot material drift: ' + str(slot))
        require(ob.material_slots[slot].link == ('OBJECT' if variant else 'DATA'),
                'Unexpected wet slot ownership/link: ' + str(slot))
        require(sum(p.material_index == slot for p in ob.data.polygons) == 2,
                'Wet slot applied to non-target faces: ' + str(slot))
    for slot in (0, 1, 2):
        original_link = 'OBJECT' if slot == 2 else 'DATA'
        require(ob.material_slots[slot].link == original_link,
                'Protected slot ownership changed: ' + str(slot))
        if slot == 2:
            require(ob.material_slots[slot].material.name ==
                    'North Bath 3 | Clear shower glass with softened reflection',
                    'Protected glass object-level material changed')
            require(ob.data.materials[slot].name == 'MI_W1529_C_Glass__Clear_Glazing',
                    'Protected glass original mesh material changed')
        else:
            require(ob.material_slots[slot].material == ob.data.materials[slot],
                    'Protected source slot material changed')
    record = []
    for label, (slot, indices, direction) in WET.items():
        for i in indices:
            polygon = ob.data.polygons[i]
            n = (ob.matrix_world.to_3x3() @ polygon.normal).normalized()
            points = [ob.matrix_world @ ob.data.vertices[j].co for j in polygon.vertices]
            require(polygon.material_index == slot, 'Wrong assigned wet polygon slot: ' + str(i))
            require(n.dot(Vector(direction)) > 0.99999, 'Wrong wet liner normal: ' + str(i))
            require(len(points) == 3, 'Original wet polygon no longer triangle: ' + str(i))
            if label == 'west':
                require(all(abs(v.x + 13.754189491) < .00001 for v in points), 'West plane X drift')
            elif label == 'back':
                require(all(abs(v.y - 22.555004120) < .00001 for v in points), 'Back plane Y drift')
            else:
                require(all(abs(v.x + 12.255589485) < .00001 for v in points), 'East plane X drift')
            record.append({'plane': label, 'polygon': i, 'slot': slot,
                           'normal': [round(float(k), 7) for k in n]})
    return record


def verify_full(variant=None, include_packed=False):
    """Independently rederive saved integrity from original r01 baseline receipts."""
    require(bpy.app.version[:2] == (5, 3), 'Unexpected Blender version')
    require('--factory-startup' in sys.argv and '--disable-autoexec' in sys.argv,
            'Native process not factory/autoexec-isolated')
    sig = runpy.run_path(str(SIGNATURES))
    baseline = load(BASELINE)
    fixtures = load(FIXTURES)
    manifest = load(MANIFEST)
    require(sha(MANIFEST) == EXPECTED_MANIFEST_SHA, 'Camera manifest SHA drift')
    require(sha(FIXTURES) == EXPECTED_FIXTURE_SHA, 'Fixture lock SHA drift')
    require(baseline['summary']['sourceSha256'] == SOURCE_SHA, 'Baseline source SHA drift')
    require(sha(SOURCE) == SOURCE_SHA, 'Original North r01 SHA drift')
    require(manifest['sourceScenes']['North']['sourceSha256'] == SOURCE_SHA,
            'Manifest baseline source mismatch')
    require(len(manifest['views']) == 28 and sum(bool(v['framingOverride']) for v in manifest['views']) == 6,
            '28 views / six r02 overrides drift')
    scene = bpy.context.scene
    states = object_data_states(sig)
    frozen = baseline['objectStates']
    require(len(states) == len(frozen) == 5059 and set(states) == set(frozen),
            '5059 original scene object names/count changed')
    modifications = []
    for name in sorted(states):
        actual = states[name]
        expected = frozen[name]
        if name == N3 and variant:
            for idx in (3, 4, 5):
                require(actual['materials'][idx] == proxy_name(variant),
                        'Target material binding not matching proxy')
                actual['materials'][idx] = expected['materials'][idx]
            modifications.append({'object': name, 'properties': ['materialSlots[3]', 'materialSlots[4]', 'materialSlots[5]']})
        require(actual == expected, 'Original object transform/flags/data/identity/fixture change: ' + name)
    original = set(scene.objects)
    all_data = set(bpy.data.objects)
    orphan_names = sorted(o.name for o in all_data - original)
    require(set(orphan_names).issubset(ORPHANS), 'Unknown orphan/data-only object created')
    require(not (set(scene.objects) - set(bpy.data.objects)), 'Scene has objects missing from bpy.data')
    require(sum(o.type == 'CAMERA' for o in scene.objects) == 49, 'Original 49 cameras changed')
    require(sum(o.type == 'LIGHT' for o in scene.objects) == 141, 'Original 141 lights changed')
    for cname, expected in baseline['cameras'].items():
        cam = scene.objects.get(cname)
        require(cam and cam.type == 'CAMERA', 'Saved camera missing: ' + cname)
        require(all(abs(float(cam.matrix_world[r][c]) - float(expected['matrix'][r][c])) < 0.000001
                    for r in range(4) for c in range(4)), 'Saved camera matrix drift: ' + cname)
        require(rna_settings(cam.data, sig['scalar']) == expected['settings'],
                'Saved camera optics changed: ' + cname)
        require(rna_settings(cam.data.dof, sig['scalar']) == expected['dof'],
                'Saved camera DOF changed: ' + cname)
    for lname, expected in baseline['lights'].items():
        light = scene.objects.get(lname)
        require(light and light.type == 'LIGHT', 'Original light missing: ' + lname)
        require(all(abs(float(light.matrix_world[r][c]) - float(expected['matrix'][r][c])) < 0.000001
                    for r in range(4) for c in range(4)), 'Light matrix drift: ' + lname)
        require(rna_settings(light.data, sig['scalar']) == expected['settings'],
                'Original light settings drift: ' + lname)
        require(sig['graph'](light.data.node_tree) == expected['graph'],
                'Original light graph drift: ' + lname)
    require(fixtures['North']['assemblyCount'] == 46, '46 assembly lock mismatch')
    count_fixture_objects = 0
    for ass in fixtures['North']['assemblies']:
        for name, expected_state in ass['expectedObjects'].items():
            require(states[name] == expected_state or
                    (name == N3 and {**states[name], 'materials': frozen[name]['materials']} == expected_state),
                    'Fixture assembly state drift: ' + name)
            count_fixture_objects += 1
    require(count_fixture_objects >= 210, 'Fixture lock inventory incomplete')
    wet = check_wet_mesh(variant)
    geometry = sig['geometry_digest']()
    require(geometry == SOURCE_GEOM, 'Geometry + polygons + UVs + curves fingerprint changed')
    if variant:
        old_materials_digest = digest_original_materials(sig, proxy_name(variant))
        require(old_materials_digest == SOURCE_MATERIALS,
                'Protected original material/node/world fingerprint differs from r01')
        material_list = set(m.name for m in bpy.data.materials)
        require(material_list == set(baseline['materials']) | {proxy_name(variant)},
                'Original materials missing or unexplained extra material')
        mat = bpy.data.materials[proxy_name(variant)]
        require(mat.use_nodes and len(mat.node_tree.nodes) == 2 and len(mat.node_tree.links) == 1,
                'Proxy material graph not strictly output + one BSDF')
        require(sorted(n.bl_idname for n in mat.node_tree.nodes) ==
                ['ShaderNodeBsdfDiffuse', 'ShaderNodeOutputMaterial'], 'Proxy graph node types drift')
        diffuse = next(n for n in mat.node_tree.nodes if n.bl_idname == 'ShaderNodeBsdfDiffuse')
        expected_rgb = VARIANTS[variant][1]
        linear = [linear_channel(c) for c in expected_rgb]
        for idx in range(3):
            require(abs(float(diffuse.inputs['Color'].default_value[idx]) - linear[idx]) < .000001,
                    'Proxy scene-linear color differs from source median')
        require(isclose(float(diffuse.inputs['Roughness'].default_value), 0., abs_tol=.000001),
                'Proxy neutral BSDF roughness changed')
    else:
        old_materials_digest = sig['material_digest']()
        require(old_materials_digest == SOURCE_MATERIALS,
                'Original material/node/world fingerprint drift')
    image_inventory = {}
    require(set(im.name for im in bpy.data.images) == {im['name'] for im in baseline['images']},
            'Original packed image inventory changed')
    if include_packed:
        for frozen_image in baseline['images']:
            im = bpy.data.images[frozen_image['name']]
            packs = [entry.packed_file for entry in im.packed_files] if hasattr(im, 'packed_files') else []
            if not packs and im.packed_file:
                packs = [im.packed_file]
            require(len(packs) == len(frozen_image['packed']), 'Packed image count changed: ' + im.name)
            for pi, old in zip(packs, frozen_image['packed']):
                require(pi.size == old['bytes'] and sha256(pi.data).hexdigest() == old['sha256'],
                        'Original packed image bytes changed: ' + im.name)
            image_inventory[im.name] = len(packs)
    return {
        'status': 'NATIVE_SOURCE_LOCKS_MATCH_EXCEPT_ALLOWED_PROXY',
        'variant': variant or 'immutable source', 'scene_objects': len(scene.objects),
        'data_objects': len(bpy.data.objects), 'orphan_data_only': orphan_names,
        'orphan_source_missing_on_save': sorted(ORPHANS - set(orphan_names)),
        'original_cameras': 49, 'original_lights': 141,
        'fixture_assemblies': 46, 'fixture_object_refs_checked': count_fixture_objects,
        'selected_views': 28, 'r02_runtime_overrides': 6,
        'geometry_uv_curve_fingerprint': geometry,
        'protected_materials_world_fingerprint': old_materials_digest,
        'original_packed_images': len(bpy.data.images),
        'original_packed_bytes_checked': include_packed,
        'wet_polygons': wet, 'allowed_object_changes': modifications,
        'source_sha': sha(SOURCE), 'original_scene_camera': scene.camera.name if scene.camera else None,
    }


def build(variant):
    require(Path(bpy.data.filepath).resolve() == SOURCE.resolve(), 'Build must open immutable source')
    destination = model_path(variant)
    artifact_path(DERIVATIVES, destination.name)
    before = verify_full(None, include_packed=False)
    ob = bpy.context.scene.objects[N3]
    require(proxy_name(variant) not in bpy.data.materials, 'Duplicate proxy material')
    proxy = bpy.data.materials.new(proxy_name(variant))
    proxy.use_nodes = True
    nodes = proxy.node_tree.nodes
    nodes.clear()
    surface = nodes.new('ShaderNodeBsdfDiffuse')
    output = nodes.new('ShaderNodeOutputMaterial')
    linear = [linear_channel(c) for c in VARIANTS[variant][1]]
    surface.inputs['Color'].default_value = (*linear, 1.0)
    surface.inputs['Roughness'].default_value = 0.
    proxy.node_tree.links.new(surface.outputs['BSDF'], output.inputs['Surface'])
    proxy.diffuse_color = (*linear, 1.0)
    for idx in (3, 4, 5):
        ob.material_slots[idx].link = 'OBJECT'
        ob.material_slots[idx].material = proxy
    for idx, old in ((3, OLD[0]), (4, OLD[1]), (5, OLD[2])):
        require(ob.data.materials[idx].name == old, 'Source mesh material altered on proxy assignment')
    after = verify_full(variant, include_packed=False)
    require(before['geometry_uv_curve_fingerprint'] == after['geometry_uv_curve_fingerprint'],
            'Unexpected geometry drift during color-only build')
    require(sha(SOURCE) == SOURCE_SHA, 'Source r01 changed before save')
    bpy.ops.wm.save_as_mainfile(filepath=str(destination), check_existing=False,
                                compress=True, relative_remap=False)
    require(destination.exists() and destination.stat().st_size > 100_000_000,
            'Derivative was not actually saved as expected')
    require(sha(SOURCE) == SOURCE_SHA, 'Original source changed during save')
    report = {'status': 'DERIVATIVE_SAVED_PENDING_INDEPENDENT_FRESH_REOPEN', 'variant': variant,
              'photo_srgb8': VARIANTS[variant][1], 'photo_hex': VARIANTS[variant][2],
              'scene_linear_rgb': linear, 'shader': 'Diffuse BSDF, roughness=0, opaque',
              'source_sha_before': before['source_sha'], 'source_sha_after': sha(SOURCE),
              'model_file': str(destination), 'derivative_size': destination.stat().st_size,
              'derivative_sha': sha(destination), 'source_native_integrity': before,
              'post_proxy_native_integrity': after, 'saved_scene_camera_unmodified': True,
              'rendered': False, 'sources_or_originals_edited': False}
    write('DIAG01_' + variant + '_BUILD_RECEIPT.json', report)
    print('DIAG01_BUILD_OK ' + variant + ' ' + report['derivative_sha'], flush=True)


def verify(variant):
    path = model_path(variant)
    require(Path(bpy.data.filepath).resolve() == path, 'Fresh readback opened wrong path')
    saved = load(EVIDENCE / ('DIAG01_' + variant + '_BUILD_RECEIPT.json'))
    require(sha(path) == saved['derivative_sha'], 'Saved derivative SHA drift since build')
    result = verify_full(variant, include_packed=True)
    require(result['original_scene_camera'] == saved['source_native_integrity']['original_scene_camera'],
            'Saved derivative active camera altered')
    report = {'status': 'SAVED_DERIVATIVE_NATIVE_READBACK_CONSISTENT', 'variant': variant,
              'model_sha': sha(path), 'source_sha': sha(SOURCE), 'model_path': str(path),
              'native': result, 'was_fresh_process': True, 'render_invoked': False,
              'original_materials_remain_in_source_mesh': True}
    write('DIAG01_' + variant + '_READBACK.json', report)
    print('DIAG01_READBACK_OK ' + variant + ' ' + report['model_sha'], flush=True)


def configure_render(scene):
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'GPU'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'OPTIX'
    devices = prefs.get_devices_for_type('OPTIX')
    for device in devices:
        device.use = device.type == 'OPTIX' and '4080' in device.name
    chosen = [d.name for d in devices if d.use]
    require(len(chosen) == 1, 'Expected exactly one RTX 4080 OptiX GPU: ' + str([(d.name, d.type) for d in devices]))
    scene.cycles.samples = 32
    scene.cycles.use_adaptive_sampling = False
    scene.cycles.time_limit = 0
    scene.cycles.seed = 0
    scene.cycles.use_animated_seed = False
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = 'OPTIX'
    scene.render.resolution_x = 800
    scene.render.resolution_y = 600
    scene.render.resolution_percentage = 100
    scene.render.use_border = False
    scene.render.film_transparent = False
    scene.render.image_settings.file_format = 'JPEG'
    scene.render.image_settings.quality = 95
    scene.render.use_persistent_data = True
    require(scene.view_settings.view_transform == 'AgX', 'Original AgX transform changed')
    require('Medium High Contrast' in scene.view_settings.look, 'Original AgX look changed')
    require(abs(scene.view_settings.exposure - (-.3400000035762787)) < .00001,
            'Original source exposure changed')
    return chosen


def compare_matrix(current, reference, what):
    residual = max(abs(float(current[r][c]) - float(reference[r][c]))
                   for r in range(4) for c in range(4))
    require(residual < .000001, what + ' full 4x4 matrix drift: ' + str(residual))
    return residual


def render(variant):
    path = model_path(variant)
    require(Path(bpy.data.filepath).resolve() == path, 'Render process loaded wrong derivative')
    readback = load(EVIDENCE / ('DIAG01_' + variant + '_READBACK.json'))
    require(readback['status'] == 'SAVED_DERIVATIVE_NATIVE_READBACK_CONSISTENT',
            'Readback gate has not passed')
    require(readback['model_sha'] == sha(path) and sha(SOURCE) == SOURCE_SHA,
            'Source/derivative SHA drift before rendering')
    manifest = load(MANIFEST)
    source = manifest['sourceScenes']['North']
    scene = bpy.context.scene
    require(scene.camera and scene.camera.name == readback['native']['original_scene_camera'],
            'Saved active camera modified by render process before run')
    require(abs(scene.view_settings.exposure - source['view']['exposure']) < .000001,
            'Source exposure settings drift')
    chosen_gpu = configure_render(scene)
    original_camera = scene.camera
    temp_name = 'DIAG01 TEMPORARY CAMERA NEVER SAVED'
    temp_fill = 'DIAG01 TEMPORARY 10W FILL NEVER SAVED'
    require(temp_name not in bpy.data.objects and temp_fill not in bpy.data.objects,
            'Temporary render object conflicts with source identity')
    cam_data = bpy.data.cameras.new(temp_name)
    cam = bpy.data.objects.new(temp_name, cam_data)
    scene.collection.objects.link(cam)
    light_data = bpy.data.lights.new(temp_fill, 'AREA')
    light = bpy.data.objects.new(temp_fill, light_data)
    scene.collection.objects.link(light)
    if hasattr(light, 'visible_glossy'):
        light.visible_glossy = False
    results = []
    try:
        views = [v for v in manifest['views']
                 if v['unit'] == 'North' and v['label'] in ('Bath-3-shower', 'Bath-3-vanity')]
        require(len(views) == 2, 'Two original North Bath3 selected views missing')
        views.sort(key=lambda v: ('Bath-3-shower', 'Bath-3-vanity').index(v['label']))
        for view in views:
            camera_info = view['camera']
            require(camera_info['kind'] == 'temporary_review_camera', 'Unexpected camera kind')
            data = camera_info['settings']
            for prop in ('type', 'lens', 'lens_unit', 'sensor_fit', 'sensor_width',
                         'sensor_height', 'shift_x', 'shift_y', 'clip_start', 'clip_end', 'ortho_scale'):
                setattr(cam_data, prop, data[prop])
            cam_data.dof.use_dof = camera_info['dof']['use_dof']
            cam.matrix_world = Matrix(camera_info['matrixWorld'])
            cam_residual = compare_matrix(cam.matrix_world, camera_info['matrixWorld'], 'Temporary camera')
            light_info = view['reviewFill']
            require(light_info['enabled'] is True and light_info['type'] == 'AREA',
                    'Original review fill omitted')
            light_data.energy = light_info['energyW']
            light_data.shape = light_info['shape']
            light_data.size = light_info['sizeM']
            light.matrix_world = Matrix(light_info['matrixWorld'])
            fill_residual = compare_matrix(light.matrix_world, light_info['matrixWorld'], 'Temporary fill')
            light.hide_render = False
            scene.camera = cam
            dest = artifact_path(RAW, 'RAW_NOT_FOR_REVIEW_' + variant + '_' + view['label'] + '-v001.jpg')
            scene.render.filepath = str(dest)
            started = time.time()
            bpy.ops.render.render(write_still=True)
            require(dest.exists() and dest.stat().st_size > 5_000, 'Render file missing/empty')
            info = {'variant': variant, 'view': view['label'], 'original_view_source_sha': view['sourceGallerySha256'],
                    'cameraAndFillSha256': view['cameraAndFillSha256'],
                    'camera_full_matrix_max_residual': cam_residual,
                    'fill_full_matrix_max_residual': fill_residual,
                    'temp_camera_name': cam.name, 'temp_fill_name': light.name,
                    'camera_lens_mm': cam_data.lens, 'camera_type': cam_data.type,
                    'output': str(dest), 'sha256': sha(dest), 'bytes': dest.stat().st_size,
                    'duration_s': round(time.time() - started, 2), 'resolution': [800, 600],
                    'samples': 32, 'fixed_samples': True, 'time_limit_seconds': 0,
                    'seed': 0, 'denoiser': 'OPTIX', 'gpu': chosen_gpu,
                    'world_digest_from_manifest': source['worldSha256'],
                    'lights_digest_from_manifest': source['lightsSha256'],
                    'AgX': source['view'], 'shader': 'Diffuse BSDF neutral roughness=0',
                    'photo_srgb_hex': VARIANTS[variant][2]}
            results.append(info)
            print('DIAG01_RENDER_DONE ' + json.dumps({'variant': variant, 'view': view['label'],
                                                      'sha256': info['sha256'], 'seconds': info['duration_s']}), flush=True)
    finally:
        scene.camera = original_camera
        bpy.data.objects.remove(cam, do_unlink=True)
        bpy.data.objects.remove(light, do_unlink=True)
        bpy.data.cameras.remove(cam_data)
        bpy.data.lights.remove(light_data)
    require(len(results) == 2, 'Expected exactly two renders for state')
    require(len(scene.objects) == 5059 and len([ob for ob in scene.objects if ob.type == 'CAMERA']) == 49,
            'Temporary camera was not removed cleanly')
    require(sha(path) == readback['model_sha'] and sha(SOURCE) == SOURCE_SHA,
            'Saved .blend or immutable source bytes changed by render-only process')
    require(scene.camera.name == readback['native']['original_scene_camera'], 'Original scene camera not restored')
    report = {'status': 'TWO_RAW_RENDERED_IN_SEQUENTIAL_GPU_PROCESS_AWAITING_PERMANENT_LABELS',
              'variant': variant, 'model_sha_unchanged': sha(path), 'source_sha_unchanged': sha(SOURCE),
              'in_memory_only_camera_fill_removed': True, 'scene_was_saved': False,
              'render_settings': {'resolution': [800, 600], 'samples': 32, 'fixed': True,
                                  'time_limit': 0, 'seed': 0, 'denoiser': 'OPTIX',
                                  'gpu': chosen_gpu, 'view_transform': source['view']},
              'views': results}
    write('DIAG01_' + variant + '_RENDER_RECEIPT.json', report)
    print('DIAG01_RENDER_PAIR_OK ' + variant, flush=True)


def main():
    require('--' in sys.argv, 'Mode / variant arguments missing')
    mode, variant = sys.argv[sys.argv.index('--') + 1:]
    require(mode in ('build', 'verify', 'render') and variant in VARIANTS,
            'Only authorized DIAG01 native modes and states allowed')
    target = SOURCE if mode == 'build' else model_path(variant)
    require(Path(bpy.data.filepath).resolve() == target.resolve(),
            'Loaded Blender .blend path is wrong for requested stage')
    try:
        if mode == 'build':
            build(variant)
        elif mode == 'verify':
            verify(variant)
        else:
            render(variant)
    except Exception as exc:
        err = {'status': 'DIAG01_STOP_NATIVE_ERROR', 'mode': mode, 'variant': variant,
               'error': str(exc), 'traceback': traceback.format_exc(),
               'opened_path': bpy.data.filepath, 'source_sha': sha(SOURCE) if SOURCE.exists() else None,
               'scene_saved_by_this_error_handler': False}
        try:
            write('DIAG01_' + variant + '_' + mode.upper() + '_ERROR.json', err)
        except Exception as secondary:
            print('DIAG01_SECONDARY_ERROR_WHILE_LOGGING ' + str(secondary), flush=True)
        print('DIAG01_STOP ' + mode + ' ' + variant + ' ' + str(exc), flush=True)
        raise


if __name__ == '__main__':
    main()
