"""Read-only crash recovery snapshot of saved Phase21 .umap packages.
No Unreal editor APIs, no source edits, no OS/UI changes.
"""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,shutil
BASE=Path(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland\review\phase21\recovery')
CONTENT=Path(r'D:\Unreal_Engine_Projects\Wieland1527 5.9\Content')
SNAP=BASE/'R33_PRE_RECOVERY_SAVED_MAP_SNAPSHOT_20261116'
if SNAP.exists():raise RuntimeError('Snapshot already exists: refuse overwriting')
SNAP.mkdir(parents=True)
files=[
'Wieland1529/Furnishing/Phase21/L_W1529_Phase21_Furnished.umap',
'Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_NorthTriplex_P21.umap',
'Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_SouthTriplex_P21.umap',
'Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_NorthPenthouse_P21.umap',
'Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_SouthPenthouse_P21.umap']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
rows=[]
for rel in files:
 src=CONTENT/rel
 if not src.is_file(): raise RuntimeError('Expected Phase21 source package missing '+str(src))
 dst=SNAP/rel
 dst.parent.mkdir(parents=True,exist_ok=True)
 before=sha(src)
 shutil.copy2(src,dst)
 after=sha(dst)
 if before!=after:raise RuntimeError('Snapshot SHA mismatch '+str(src))
 rows.append({'relative_path':rel,'source_path':str(src),'snapshot_path':str(dst),'bytes':src.stat().st_size,'sha256':after,'source_mtime_utc':datetime.fromtimestamp(src.stat().st_mtime,timezone.utc).isoformat()})
originals=['Wieland1529/L_Site_M4.umap',*[f'Wieland1529/Interiors/Levels/L_W1529_{u}.umap' for u in ('NorthTriplex','SouthTriplex','NorthPenthouse','SouthPenthouse')]]
protected=[{'relative_path':rel,'exists':(CONTENT/rel).is_file(),'sha256':sha(CONTENT/rel) if (CONTENT/rel).is_file() else None} for rel in originals]
oldfile=BASE/'R12_CRASH_RECOVERY_DISK_BASELINE.json'
compares={}
if oldfile.is_file():
 old=json.loads(oldfile.read_text(encoding='utf-8-sig'))
 bypath={x['file']:x for x in old.get('assets',[])}
 for o in protected:
  key=o['relative_path'];compares[key]=by_path_hash=({"matches_r12":o['sha256']==bypath[key]['sha256']} if key in bypath else {"matches_r12":None})
log=Path(r'D:\Unreal_Engine_Projects\Wieland1527 5.9\Saved\Logs\Wieland1527_3.log')
lines=log.read_text(encoding='utf-8',errors='replace').splitlines() if log.is_file() else []
terms=('E_OUTOFMEMORY','Out of video memory','Physical Memory:','Virtual Memory:','CreateCommittedResource failed','Crash in runnable thread')
crash_lines=[line for line in lines if any(term in line for term in terms)]
(SNAP/'R33_CRASH_LOG_ERRORS_ONLY.txt').write_text('\n'.join(crash_lines[-100:])+'\n',encoding='utf-8')
report={'schema':'phase21.r33.saved_level_recovery_snapshot.v1','created_utc':datetime.now(timezone.utc).isoformat(),
'snapshot_status':'VERIFIED_FIVE_NATIVE_MAP_COPIES_SHA256_MATCH','original_unmodified_by_snapshot':True,'unreal_editor_calls':0,
'save_all_calls':0,'source_project_package_replacements':0,'saved_map_count':len(rows),'saved_maps':rows,
'protected_origins':protected,'r12_original_hash_comparison':compares,'log_excerpt_file':str(SNAP/'R33_CRASH_LOG_ERRORS_ONLY.txt'),
'last_accepted_new_scene_actors':50,'last_accepted_hidden_old_furniture_actors':195,
'recent_living_dining_spawns':'FAILED_AND_ROLLED_BACK_NO_NAMED_SAVE','followup':'Do not automatically restore older autosaves over these named source copies.'}
out=SNAP/'R33_SNAPSHOT_MANIFEST.json'
out.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print('R33_CREATED '+str(SNAP))
print('SAVED_MAP_COUNT',len(rows),'SAVED_MAP_BYTES',sum(r['bytes'] for r in rows))
for r in rows:print('PRESERVED',r['relative_path'],r['bytes'],r['sha256'][:16])
print('ORIGINAL_MAPS_MATCH_R12',compares)
