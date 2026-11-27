import bpy, json
from pathlib import Path
from mathutils import Vector

OUT = Path(__file__).resolve().parent
FT = 3.280839895013123
BASE_NAME = '01 | Phase1 Nov25 - R18 extended adjacent context'
base = bpy.data.scenes.get(BASE_NAME)
if base is None:
    raise RuntimeError('Missing controlling Phase 1 scene: ' + BASE_NAME)

def world_box(obj):
    pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    mn = [min(p[i] for p in pts) for i in range(3)]
    mx = [max(p[i] for p in pts) for i in range(3)]
    return [mn, mx]

def box_union(items):
    boxes = [world_box(o) for o in items]
    if not boxes:
        return None
    mn = [min(b[0][i] for b in boxes) for i in range(3)]
    mx = [max(b[1][i] for b in boxes) for i in range(3)]
    return {
        'min_m': [round(v, 6) for v in mn],
        'max_m': [round(v, 6) for v in mx],
        'size_ft': [round((mx[i] - mn[i]) * FT, 4) for i in range(3)],
    }

def object_record(o):
    b = world_box(o)
    props = {k: o[k] for k in o.keys() if k != '_RNA_UI'}
    return {
        'name': o.name,
        'type': o.type,
        'collections': sorted(c.name for c in o.users_collection),
        'bounds_ft': [[round(v * FT, 4) for v in p] for p in b],
        'size_ft': [round((b[1][i] - b[0][i]) * FT, 4) for i in range(3)],
        'props': props,
        'materials': [m.name if m else None for m in getattr(o.data, 'materials', [])],
        'verts': len(o.data.vertices) if o.type == 'MESH' else None,
        'faces': len(o.data.polygons) if o.type == 'MESH' else None,
    }

all_objects = list(base.objects)
floor_data = {}
for level in ['LL', '1F', '2F', 'RF']:
    token = 'P1_' + level
    floor_objs = [o for o in all_objects if any(token in c.name for c in o.users_collection)]
    cats = {}
    for cat in ['Walls and openings', 'Slabs and finishes', 'Cabinetry and fixtures', 'CAD evidence']:
        members = [o for o in floor_objs if any(cat in c.name for c in o.users_collection)]
        cats[cat] = {
            'count': len(members),
            'bounds': box_union(members),
            'objects': [object_record(o) for o in members],
        }
    floor_data[level] = {'count': len(floor_objs), 'categories': cats}

tokens = ['stair', 'helix', 'riser', 'tread', 'landing', 'guard', 'handrail', 'doghouse', 'parapet', 'scupper', 'garage']
special = [o for o in all_objects if any(t in (o.name + ' ' + ' '.join(c.name for c in o.users_collection)).lower() for t in tokens)]
doors_windows = [o for o in all_objects if any(k in o.keys() for k in ['door_mark', 'window_mark']) or any(t in o.name.lower() for t in ['door', 'window', 'glazing'])]
window_groups = {}
door_groups = {}
for o in all_objects:
    mark = o.get('window_mark')
    if mark:
        window_groups.setdefault(str(mark), []).append(o)
    mark = o.get('door_mark')
    if mark:
        door_groups.setdefault(str(mark), []).append(o)

camera_names = sorted(o.name for o in all_objects if o.type == 'CAMERA')
report = {
    'source_file': bpy.data.filepath,
    'scene': base.name,
    'revision': base.get('revision'),
    'scenes_total': len(bpy.data.scenes),
    'objects_total': len(bpy.data.objects),
    'base_scene_objects': len(all_objects),
    'base_scene_meshes': sum(o.type == 'MESH' for o in all_objects),
    'floor_data': floor_data,
    'special_objects': [object_record(o) for o in special],
    'door_window_objects': [object_record(o) for o in doors_windows],
    'window_groups': {k: {'count': len(v), 'bounds': box_union(v), 'objects': [o.name for o in v]} for k, v in sorted(window_groups.items())},
    'door_groups': {k: {'count': len(v), 'bounds': box_union(v), 'objects': [o.name for o in v]} for k, v in sorted(door_groups.items())},
    'cameras': camera_names,
    'materials_total': len(bpy.data.materials),
    'file_images_total': sum(i.source == 'FILE' for i in bpy.data.images),
    'packed_images_total': sum(i.source == 'FILE' and bool(i.packed_file) for i in bpy.data.images),
    'libraries_total': len(bpy.data.libraries),
    'unlinked_objects': [o.name for o in bpy.data.objects if not o.users_collection],
}
(OUT / 'R32_NATIVE_GEOMETRY_AUDIT.json').write_text(json.dumps(report, indent=2, default=str), encoding='utf-8')
summary = {
    'file': report['source_file'],
    'scene': report['scene'],
    'revision': report['revision'],
    'scenes': report['scenes_total'],
    'objects': report['objects_total'],
    'base_scene_objects': report['base_scene_objects'],
    'floors': {k: {'count': v['count'], 'categories': {c: {'count': x['count'], 'bounds': x['bounds']} for c, x in v['categories'].items()}} for k, v in floor_data.items()},
    'special_objects': len(special),
    'door_window_objects': len(doors_windows),
    'window_groups': report['window_groups'],
    'door_groups': report['door_groups'],
    'cameras': camera_names,
    'images_packed': [report['packed_images_total'], report['file_images_total']],
    'unlinked': len(report['unlinked_objects']),
}
(OUT / 'R32_NATIVE_GEOMETRY_SUMMARY.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
print(json.dumps(summary, indent=2), flush=True)
