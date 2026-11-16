"""Checkpoint only exact named-saved Phase21 UE5.9 map packages after actual
R103/R107/R112/R114/R116 decoration batches. No engine calls or map edits."""
from pathlib import Path
from datetime import datetime,timezone
import hashlib,json,shutil
BASE=Path(r'E:\Claude\3D-Model-Workflow\.claude\worktrees\1529-wieland-scene-plan-e84a03\docs\unreal\1529_wieland\review\phase21')
CONTENT=Path(r'D:\Unreal_Engine_Projects\Wieland1527 5.9\Content')
OUTDIR=BASE/'recovery/R120_POST_553_P21_SAVED_MAPS_CHECKPOINT_20261116'
if OUTDIR.exists():raise RuntimeError('Refuse checkpoint overwrite')
FILES=['Wieland1529/Furnishing/Phase21/L_W1529_Phase21_Furnished.umap',*[f'Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_{u}_P21.umap' for u in ('NorthTriplex','SouthTriplex','NorthPenthouse','SouthPenthouse')]]
SOURCES=['Wieland1529/L_Site_M4.umap',*[f'Wieland1529/Interiors/Levels/L_W1529_{u}.umap' for u in ('NorthTriplex','SouthTriplex','NorthPenthouse','SouthPenthouse')]]
prior=BASE/'recovery/R99_POST_383_P21_SAVED_ASSETS_CHECKPOINT_20261116/R99_POST_383_SAVED_MAPS_AND_ASSETS_MANIFEST.json'
d=json.loads(prior.read_text(encoding='utf-8'))
baseline={entry['relative_content_path']:entry['sha256'].lower() for entry in d['all_checkpoint_files']}
baseline.update({entry['file']:entry['source_sha256'].lower() for entry in d['protected_originals']})
receipts=[
  'placement/R103_NPH_BATH_COUNTERTOP_SOAP_ACTUAL_NATIVE_RECEIPT.json',
  'placement/R107B_NT_NorthTriplex_BATH_SOAP_NATIVE_RECEIPT.json',
  'placement/R107C_ST_SouthTriplex_BATH_SOAP_NATIVE_RECEIPT.json',
  'placement/R113A_ST_SOURCE_TABLETOP_INSTALLED_READBACK.json',
  'placement/R114A_NT_NorthTriplex_TABLE_VIGNETTES_NATIVE_RECEIPT.json',
  'placement/R114B_NPH_NorthPenthouse_TABLE_VIGNETTES_NATIVE_RECEIPT.json',
  'placement/R114C_SPH_SouthPenthouse_TABLE_VIGNETTES_NATIVE_RECEIPT.json',
  'placement/R116A_SPH_SouthPenthouse_BEDROOM_NIGHTSTAND_DECOR_RECEIPT.json',
  'placement/R116B_NPH_NorthPenthouse_BEDROOM_NIGHTSTAND_DECOR_RECEIPT.json',
  'placement/R116C_NT_NorthTriplex_BEDROOM_NIGHTSTAND_DECOR_RECEIPT.json',
  'placement/R116D_ST_SouthTriplex_BEDROOM_NIGHTSTAND_DECOR_RECEIPT.json',
  'placement/R119A_ST_SouthTriplex_BED_THROW_NATIVE_RECEIPT.json',
  'placement/R119B_NT_NorthTriplex_BED_THROW_NATIVE_RECEIPT.json',
  'placement/R119C_NPH_NorthPenthouse_BED_THROW_NATIVE_RECEIPT.json',
  'placement/R119D_SPH_SouthPenthouse_BED_THROW_NATIVE_RECEIPT.json']
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
new_count=0;new_receipts=[]
for rel in receipts:
 f=BASE/rel
 if not f.is_file():raise RuntimeError('Missing receipt '+rel)
 r=json.loads(f.read_text(encoding='utf-8'))
 if rel.endswith('R113A_ST_SOURCE_TABLETOP_INSTALLED_READBACK.json'):
  if r.get('status')!='PASS_16_ACTUAL_ST_TABLETOP_ACTORS_SAVED':raise RuntimeError('R113 not accepted')
  n=int(r['actual_visible_actor_count'])
 else:
  if not str(r.get('status','')).startswith('PASS'):raise RuntimeError('Nonaccepted receipt '+rel)
  n=int(r.get('new_actor_count',r.get('actual_new_actors',0)))
 if n<=0:raise RuntimeError('Receipt has zero installed actors '+rel)
 new_count+=n;new_receipts.append({'receipt':rel,'sha256':sha(f),'new_actor_count':n})
if new_count!=170:raise RuntimeError('Expected 140 actual new actors, found '+str(new_count))
old_count=int(d['accepted_new_actors']['total'])
if old_count!=383:raise RuntimeError('R99 baseline count changed')
OUTDIR.mkdir(parents=True)
files=[]
for rel in FILES:
 src=CONTENT/rel
 if not src.is_file():raise RuntimeError('Missing saved copy '+rel)
 dest=OUTDIR/rel
 dest.parent.mkdir(parents=True,exist_ok=True)
 h=sha(src)
 shutil.copy2(src,dest)
 if sha(dest)!=h:raise RuntimeError('Checkpoint copy mismatch '+rel)
 files.append({'relative_content_path':rel,'source_file':str(src),'snapshot_file':str(dest),'bytes':src.stat().st_size,'sha256':h,'mtime_utc':datetime.fromtimestamp(src.stat().st_mtime,timezone.utc).isoformat()})
origins=[]
for rel in SOURCES:
 src=CONTENT/rel
 if not src.exists():raise RuntimeError('Missing source original '+rel)
 h=sha(src)
 # Source R99 contains asset hashes; verify immutable originals where available.
 known=baseline.get(rel)
 origins.append({'relative_content_path':rel,'sha256':h,'matches_R99':h==known if known else None})
 if known and known!=h:raise RuntimeError('Original architectural source hash changed '+rel)
report={
 'schema':'phase21.r120.saved_map_checkpoint_after_actual_170_decor_actor_installations.v1',
 'created_utc':datetime.now(timezone.utc).isoformat(),
 'status':'PASS_ALL_FIVE_SAVED_MAPS_CHECKSUM_BACKED_UP',
 'previous_R99_new_furniture_and_decor_actors':old_count,
 'new_actually_installed_decor_actor_count_since_R99':new_count,
 'total_installed_P21_new_actors_expected':old_count+new_count,
 'old_loose_original_actors_hidden':195,
 'original_material_overrides_retained_R99':14,
 'receipts':new_receipts,
 'maps':files,
 'protected_original_maps':origins,
 'snapshot_source_files_modified':False,
 'unreal_editor_operations':0,
 'source_map_saves':0,
 'save_all':False
}
(OUTDIR/'R120_SAVED_P21_MAPS_MANIFEST.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print('R120_CHECKPOINT '+json.dumps({'status':report['status'],'new_installed_since_R99':new_count,'total_installed_new_actors':old_count+new_count,'maps':len(files),'bytes':sum(e['bytes'] for e in files),'protected_origins':sum(o['matches_R99'] is not False for o in origins),'destination':str(OUTDIR)}))



