"""Offline, read-only scene and delivery acceptance from prime-exported receipts.

Runs without Unreal, network, rendering or mutations outside this folder.
Missing future evidence is PENDING, and inconsistencies are FAIL.
"""
import argparse
import csv
import hashlib
import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOCS = HERE.parents[3]
ATLAS = HERE.parent
NEAR = DOCS / 'review/phase20/nearby_detail'
REQUESTED = ['Grade Level', 'Roof Deck', 'Basement Tour', 'First Floor', 'Second Floor', 'Third Floor', 'Fourth Floor']
VIEWS = ['S1', 'S2', 'S3', 'S4', 'S5', 'S6', 'S9', 'D1', 'D2', 'D3', 'D4', 'D5']


def read(path):
    return json.loads(Path(path).read_text(encoding='utf-8-sig'))


def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for part in iter(lambda: f.read(1048576), b''):
            h.update(part)
    return h.hexdigest()


class Check:
    def __init__(self):
        self.rows = []

    def add(self, key, state, detail, source=None):
        assert state in ('PASS', 'FAIL', 'PENDING', 'INFO')
        self.rows.append(dict(id=key, status=state, detail=detail, evidence=str(source) if source else None))

    def expect(self, key, condition, detail, source=None):
        self.add(key, 'PASS' if condition else 'FAIL', detail, source)

    def need(self, key, path, detail):
        if not Path(path).is_file():
            self.add(key, 'PENDING', detail, path)
            return None
        return Path(path)


def visible(a):
    return not a.get('editor_hidden', True) and any(c.get('visible', False) for c in a.get('components', []))


def inspect_scene(checks, snapshot):
    f = checks.need('SCENE.snapshot', snapshot, 'Post-integration actor/asset/material/visibility export required')
    if f is None:
        return
    j = read(f)
    actors = j.get('actors', [])
    checks.expect('SCENE.counts', len(actors) == j.get('actor_count') == j.get('record_count'),
                  'Snapshot actor rows=%d, declared=%s/%s; baseline prior to atlas integration is 5181' % (len(actors), j.get('actor_count'), j.get('record_count')), f)
    checks.expect('SCENE.level', j.get('level') == '/Game/Wieland1529/L_Site_M4', str(j.get('level')), f)
    checks.expect('SCENE.clean', not j.get('errors') and not j.get('dirty_maps') and not j.get('dirty_content'),
                  'errors=%d dirty_maps=%d dirty_content=%d' % (len(j.get('errors', [])), len(j.get('dirty_maps', [])), len(j.get('dirty_content', []))), f)
    labels = Counter(a.get('label') for a in actors)
    checks.expect('SCENE.duplicate_labels', not any(v > 1 for k, v in labels.items() if k and (k.startswith('NDF_') or k.startswith('NS_'))),
                  'Repeated NDF/NS labels: %s' % [k for k,v in labels.items() if v>1 and k and (k.startswith('NDF_') or k.startswith('NS_'))][:10], f)
    by_label = {a.get('label'): a for a in actors}
    expected_facades = read(NEAR/'facade_plan.json')
    expected_streets = read(NEAR/'street_native_records.json')
    facade_imports = [json.loads(s) for s in (NEAR/'importfacade_records.jsonl').read_text(encoding='utf-8').splitlines() if s.strip()]
    target_f = {r['name']: r for r in facade_imports}
    target_s = {r['name']: r for r in expected_streets}
    f_rows = [by_label.get(k) for k in target_f]
    s_rows = [by_label.get(k) for k in target_s]
    missing_f = sorted(k for k in target_f if k not in by_label)
    missing_s = sorted(k for k in target_s if k not in by_label)
    checks.expect('SCENE.facades', len(target_f)==682 and not missing_f and all(visible(x) for x in f_rows if x),
                  'Target=%d, missing=%d, visible=%d' % (len(target_f), len(missing_f), sum(visible(x) for x in f_rows if x)), f)
    checks.expect('SCENE.streets', len(target_s)==180 and not missing_s and all(visible(x) for x in s_rows if x),
                  'Target=%d, missing=%d, visible=%d' % (len(target_s), len(missing_s), sum(visible(x) for x in s_rows if x)), f)
    mismatches = []
    for name, receipt in list(target_f.items()) + list(target_s.items()):
        actor = by_label.get(name)
        if not actor:
            continue
        components = actor.get('components') or []
        if len(components)!=1 or components[0].get('mesh')!=receipt.get('asset') or not components[0].get('materials'):
            mismatches.append(name)
        if name in target_f and components and components[0].get('materials') != receipt.get('materials'):
            mismatches.append(name+':materials')
    checks.expect('SCENE.mesh_material_match', not mismatches, 'Actor vs native import receipt mismatches=%s' % mismatches[:12], f)
    old_overlap = []
    for name in target_f:
        ident = name[4:]
        for prefix in ('ND_', 'P17Z_', 'P17T_', 'SB_'):
            a = by_label.get(prefix+ident)
            if a is not None and visible(a):
                old_overlap.append((name, prefix+ident))
    checks.expect('SCENE.exact_replacements', not old_overlap, 'Visible exact-county overlaps=%d %s' % (len(old_overlap), old_overlap[:8]), f)
    excluded = ['781075','781331']
    excluded_labels = {'ND_'+k for k in excluded} | {'NDF_'+k for k in excluded}
    checks.expect('SCENE.project_lot_exclusions', not any(visible(a) for a in actors if a.get('label','') in excluded_labels),
                  'Historic project-lot models excluded from visible geometry', f)
    for name in target_f:
        r = target_f[name]
        if r.get('expected_triangles')!=r.get('triangles') or r.get('uv_channels')!=1 or r.get('nanite') is not True or not r.get('materials'):
            checks.add('SCENE.native_geometry', 'FAIL', 'Facade receipt mismatch: '+name, NEAR/'importfacade_records.jsonl')
            break
    else:
        checks.add('SCENE.native_geometry', 'PASS', '682 native import receipts: triangle, UV, Nanite and material presence checks', NEAR/'importfacade_records.jsonl')
    checks.expect('SCENE.facade_counts', expected_facades.get('windows')==33472 and expected_facades.get('doors')==1242 and expected_facades.get('triangles')==3660954 and expected_facades.get('built')==682,
                  'Windows=%s doors=%s triangles=%s built=%s' % tuple(expected_facades.get(k) for k in ('windows','doors','triangles','built')), NEAR/'facade_plan.json')
    qc = read(NEAR/'facade_qc_all.json')
    checks.expect('SCENE.facade_offline_qc', qc.get('tested')==682 and qc.get('passed')==682 and not qc.get('failures') and len(qc.get('records',[]))==682,
                  'Facade QC tested=%s passed=%s failures=%d' % (qc.get('tested'),qc.get('passed'),len(qc.get('failures',[]))),NEAR/'facade_qc_all.json')
    streetqc = read(NEAR/'street_qc.json')
    checks.expect('SCENE.street_offline_qc', streetqc.get('tiles')==180 and streetqc.get('triangles')==138079 and streetqc.get('winding_errors')==0 and max(streetqc.get('overlap_areas_m2',{'unknown':1}).values())<0.0001 and streetqc.get('seam_upper_max_error_cm',1)<0.01 and streetqc.get('seam_road_max_error_cm',1)<0.01,
                  'Tiles=%s triangles=%s winding=%s worst seams %.7f/%.7f cm' % (streetqc.get('tiles'),streetqc.get('triangles'),streetqc.get('winding_errors'),streetqc.get('seam_upper_max_error_cm',0),streetqc.get('seam_road_max_error_cm',0)),NEAR/'street_qc.json')
    ground = read(NEAR/'ground_native_swap.json')
    ground_actor = next((a for a in actors if a.get('path')==ground['actor']),None)
    checks.expect('SCENE.ground', ground_actor is not None and visible(ground_actor) and len(ground_actor.get('components',[]))==1 and ground_actor['components'][0].get('mesh')==ground['new_asset'] and ground_actor['components'][0].get('cast_shadow') is False,
                  'Copied bare-earth terrain mesh present, visible, shadow off', f)
    variant = read(NEAR/'variant_extension.json')
    checks.expect('SCENE.variants', len(variant.get('options',[]))==4 and set(x['option'] for x in variant['options'])=={'Laser-scan model (Phase 17)','Earlier detailed buildings','Phase 4 survey massing','Earlier local buildings + updated skyline'} and all(x.get('verified_bindings',0)>=863 for x in variant['options']),
                  'Original four choices and new binding coverage; readback from saved variant receipt',NEAR/'variant_extension.json')
    checks.expect('SCENE.landmark_guard', read(NEAR/'landmark_replacement_guard.json').get('landmarks')==27 and not read(NEAR/'landmark_replacement_guard.json').get('intersection'),
                  'No landmark county IDs in facade replacements (guard receipt only)',NEAR/'landmark_replacement_guard.json')
    checks.add('SCENE.spatial_accuracy', 'PENDING', 'Scene snapshot has actor origin transforms, not measured meshes/bounds: pilot height, bays, roof shape, sidewalk surface joins, corner walls and interpenetrations need matched evidence, geometry probes and camera reviews',f)
    checks.add('SCENE.material_appearance', 'PENDING', 'Snapshot records material identities, not bound color maps, tiling scale or grazing-light seamlessness; request material assets and current imagery',f)
    checks.add('SCENE.surrounding_options_visual', 'PENDING', 'Saved option-binding count does not prove each alternative looks correct or has no coincident geometry; require four-option toggle screenshots and visibility export',f)
    checks.add('SCENE.source_identity', 'PENDING', 'Crosswalk photos/condition/rights, stable physical IDs and two adjacent buildings against measured source and atlas QA before replacing scene',f)


def inspect_capture(checks):
    final=DOCS/'review/phase20/final_extension'
    phase=(DOCS/'phase20_results.md').read_text(encoding='utf-8')
    status=next((x for x in phase.splitlines() if x.startswith('Status:')), '')
    checks.add('MEDIA.phase20_done', 'PASS' if status.startswith('Status: DONE') else 'PENDING', status, DOCS/'phase20_results.md')
    for name in ('rt','pt','grazing','profile','D1','D1S'):
        p=final/(name+'_receipt.json')
        if p.is_file():
            j=read(p)
            checks.expect('MEDIA.receipt_'+name, j.get('active') is False and not j.get('error') and j.get('settings_after',{}).get('nanite',0)==0,
                          'Actual final receipt complete, Nanite=0; check per-job settings and source timestamp',p)
        else:
            checks.add('MEDIA.receipt_'+name,'PENDING','Fresh final render/profile native receipt required',p)
    for name in VIEWS:
        p=final/'stills'/(name+'_realtime.0000.png')
        checks.add('MEDIA.rt_'+name,'PENDING' if not p.exists() else 'INFO', 'Fresh 1920x1080 image; dimensions/visible inspection required' if p.exists() else 'Fresh 1920x1080 image missing',p)
    for key in ('D1_pathtraced.0000.png',):
        p=final/'stills'/key
        checks.add('MEDIA.pathtraced','PENDING' if not p.exists() else 'INFO','D1 1920x1080, 1024 samples; inspect image and render receipt',p)
    for key in ('grazing_final_y-050_realtime.0000.png','grazing_final_y-015_realtime.0000.png'):
        p=final/'grazing'/key
        checks.add('MEDIA.grazing_'+key,'PENDING' if not p.exists() else 'INFO','Two distinct fresh 1080p grazing-light checks',p)
    for deck in ('D1','D1S'):
        lab=final/'panorama'/(deck+'_panorama_sheet_r2_labels.json')
        if lab.exists():
            labels=read(lab)
            checks.expect('MEDIA.landmarks_'+deck, len(labels)==27 and all(x.get('frame') for x in labels), '27 mapped landmark labels expected; verify visual legibility',lab)
        else:
            checks.add('MEDIA.landmarks_'+deck,'PENDING','27 labelled landmarks on fresh final panoramic sheet',lab)
    checks.add('MEDIA.performance','PENDING','Require final-model exterior/roof profiles: P95 <=16.67ms, any frame <=33.3ms, GPU mean <=14.5ms, game thread <=8.0ms, VRAM <=13GB; overruns disclosed and raw CSVs attached',DOCS/'profiles/2026-11-15_P20EXT')
    checks.add('MEDIA.settings_restoration','PENDING','Prime to supply before/after readbacks for Nanite 0, MaxAppendInstances, exposure, sun and screen message state; no automated memory guards',final)


def inspect_videos(checks):
    requests_dir = DOCS/'owner_review/paths'
    request_file = requests_dir/'RENDER_REQUEST'
    if not request_file.exists():
        archived = sorted(requests_dir.glob('RENDER_REQUEST.done_*'))
        request_file = archived[-1] if archived else request_file
    request=read(request_file) if request_file.exists() else None
    if not request:
        checks.add('VIDEOS.request','PENDING','Render request or archived .done file required to verify actual path names',requests_dir)
    else:
        checks.expect('VIDEOS.request',len(request.get('names',[]))==7 and set(request['names'])==set(REQUESTED), 'Exact seven owner-requested names, excludes saved skyline unrequested path',request_file)
    preflight=read(NEAR/'path_plan_preflight.json')
    expected={r['name']:r['summary']['frames'] for r in preflight['results']}
    checks.expect('VIDEOS.preflight', set(expected)==set(REQUESTED) and sum(expected.values())==8173, 'Offline path plans: 7 paths, 8173 frames total; collision checks pending', NEAR/'path_plan_preflight.json')
    result=DOCS/'delivery/owner_videos_result.json'
    if not result.exists():
        checks.add('VIDEOS.outcomes','PENDING','Seven final-model render outcome records are absent',result)
        return
    j=read(result)
    rows=j.get('results',[])
    mapped={x.get('name'):x for x in rows}
    checks.expect('VIDEOS.names',set(mapped)==set(REQUESTED) and len(rows)==7 and set(j.get('requested_names',[]))==set(REQUESTED), 'Exactly seven owner outcomes, no test/unrequested path',result)
    successful_times = {}
    for name in REQUESTED:
        r=mapped.get(name)
        if not r:
            checks.add('VIDEOS.'+name,'PENDING','Requested video outcome absent',result)
            continue
        if r.get('refused'):
            checks.add('VIDEOS.'+name,'FAIL','Refused; owner path must remain unaltered, report collision location: '+str(r['refused']),result)
            continue
        video=DOCS/'delivery/video_paths'/(re.sub('[^A-Za-z0-9_-]+','_',name.strip())+'.mp4')
        meta=video.with_suffix('.json')
        if not video.exists() or not meta.exists():
            checks.add('VIDEOS.'+name,'FAIL','Outcome says rendered but MP4/sidecar absent',video)
            continue
        m=read(meta)
        successful_times[name]=m.get('rendered_at')
        path=DOCS/'owner_review/paths'/(name+'.json')
        planned=expected.get(name)
        checks.expect('VIDEOS.'+name, m.get('frames')==planned==m.get('planned_frames')==m.get('frames_rendered') and m.get('resolution')==[1920,1080] and m.get('fps')==30 and m.get('path_sha256')==digest(path) and abs(m.get('duration_s',0)-planned/30)<0.08 and video.stat().st_size>0,
                      'Metadata/planned/rendered/encoded frames; source SHA and 1080p/30 fps check. MUST still use ffprobe and visual playback',meta)
    if len(successful_times)==7:
        checks.expect('VIDEOS.grade_first', all(successful_times['Grade Level'] <= t for t in successful_times.values()),
                      'Grade Level must be the first owner final video inspected before other renders',result)
    checks.add('VIDEOS.playback', 'PENDING', 'Use ffprobe -count_frames on all MP4 files and inspect first/middle/last frames plus Grade Level first, walls, eye height, motion, audio expectation; sidecar alone is not independent decode',DOCS/'delivery/video_paths')


def inspect_package(checks, folder, drive):
    if folder is None:
        checks.add('PKG.r3','PENDING','r3 path not supplied, must be new dated folder under D:/Wieland1529_delivery/package/',None)
        return
    folder=Path(folder)
    manifest=folder/'MANIFEST_SHA256.txt'
    if not manifest.exists():
        checks.add('PKG.manifest','PENDING','r3 SHA-256 manifest absent; do not mark r2 superseded',manifest)
        return
    rows=[]
    for line in manifest.read_text(encoding='utf-8').splitlines():
        if not line.strip() or line.startswith('#'):
            continue
        m=re.match(r'^([0-9a-fA-F]{64})\s+(\d+)\s+(.+)$',line)
        if not m:
            checks.add('PKG.manifest_format','FAIL','Malformed manifest line '+line[:100],manifest)
            return
        rows.append((m.group(1).lower(),int(m.group(2)),m.group(3)))
    bad=[]
    for sha,size,rel in rows:
        p=(folder/rel).resolve()
        if not p.is_relative_to(folder.resolve()) or not p.exists() or p.stat().st_size!=size or digest(p)!=sha:
            bad.append(rel)
    checks.expect('PKG.hashes',not bad and len(rows)>=1 and len({r[2] for r in rows})==len(rows),'Local SHA-256 and size checks, entries=%d, bad=%s'%(len(rows),bad[:10]),manifest)
    names={x[2] for x in rows}
    expected={'stills/'+v+'_realtime.png' for v in VIEWS}|{'stills/D1_pathtraced.png','video_paths/RENDER_RESULTS.json','DELIVERY_NOTES.md','LICENCES.csv'}|{'video_paths/'+re.sub('[^A-Za-z0-9_-]+','_',v)+'.mp4' for v in REQUESTED}
    checks.expect('PKG.complete', not (expected-names) and all('_test_' not in n for n in names) and not any('atlas' in n.lower() or 'source_photo' in n.lower() for n in names),'Required stills/videos and basic source-image exclusion, missing=%s'%sorted(expected-names), manifest)
    checks.add('PKG.image_rights','PENDING','Review all r3 files and notes for uncleared private atlas/source images or image derivatives; path/name checks alone insufficient',folder)
    if not drive:
        checks.add('PKG.drive_cloud','PENDING','F: local sync copy is not independently verified Google Drive cloud content; request Drive ID, remote metadata and file hash/content readback',folder)
    else:
        d=read(drive)
        checks.expect('PKG.drive_cloud',d.get('verified') is True and d.get('package')==folder.name and d.get('remote_id') and d.get('remote_files_checked')==len(rows)+1,'Verified cloud receipt requires actual provider evidence, distinct from mounted F: sync copy',drive)
    checks.add('PKG.r2_supersession','PENDING','Permit r2 SUPERSEDED.md only after all gates including actual Drive verification and seven complete playable videos pass; never delete r2',folder)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--snapshot',default=str(ATLAS/'ue_snapshot_20261115.json'))
    p.add_argument('--package',default=None,help='Actual r3 folder; no package generated')
    p.add_argument('--drive-receipt',default=None)
    p.add_argument('--output',default=str(HERE/'acceptance_results.json'))
    args=p.parse_args()
    checks=Check()
    inspect_scene(checks,args.snapshot)
    inspect_capture(checks)
    inspect_videos(checks)
    inspect_package(checks,args.package,args.drive_receipt)
    counts=dict(Counter(x['status'] for x in checks.rows))
    out={'generated_utc':datetime.now().astimezone().isoformat(),'scope':'read-only offline evidence; neither Unreal/renderer nor Google Drive is invoked', 'snapshot':args.snapshot,'package':args.package,'counts':counts,'release':'HOLD' if counts.get('FAIL',0) or counts.get('PENDING',0) else 'READY_FOR_OWNER_REVIEW','checks':checks.rows}
    target=Path(args.output)
    if not target.resolve().is_relative_to(HERE.resolve()):
        raise ValueError('Output must remain inside owned acceptance folder')
    target.write_text(json.dumps(out,indent=2),encoding='utf-8')
    print(json.dumps({'output':str(target),'counts':counts,'release':out['release']},indent=2))


if __name__=='__main__':
    main()
