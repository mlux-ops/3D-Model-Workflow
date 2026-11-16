"""Copy-only immutable SHA256 backup of three actual saved UE5.9 Phase21
LevelSequence assets for refined North R22 and South R22/R23 routes.
No Unreal API calls, no source or active scene modifications.
"""
import json,hashlib,shutil,datetime
from pathlib import Path
ROOT=Path(__file__).resolve().parent
PROJECT=Path(r'D:\Unreal_Engine_Projects\Wieland1527 5.9\Content\Wieland1529\Furnishing\Phase21\Walkthroughs')
DEST=ROOT/'recovery/R23_NATIVE_FURNISHED_WALKTHROUGH_SEQUENCES_20261116'
MANIFEST=DEST/'R23_NATIVE_SEQUENCE_ASSET_CHECKSUMS.json'
if DEST.exists():raise RuntimeError('R23 recovery checkpoint already exists')
ASSETS=[
 'LS_P21_North_R22_B1F2F_Furnished.uasset',
 'LS_P21_South_R22_3F_4F_Roof_Furnished.uasset',
 'LS_P21_South_R23_3F_4F_Roof_Smooth.uasset'
]
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
DEST.mkdir(parents=True)
rows=[]
for name in ASSETS:
 src=PROJECT/name
 if not src.is_file():raise RuntimeError('Native LevelSequence asset not saved '+str(src))
 dst=DEST/name
 before=sha(src)
 shutil.copy2(src,dst)
 after=sha(dst)
 if before!=after:raise RuntimeError('Copied UE LevelSequence differs from project '+str(src))
 rows.append({'name':name,'native_project_file':str(src),'recoverable_file':str(dst),'bytes':dst.stat().st_size,'sha256':after})
# The master and original architecture are deliberately not touched or moved.
doc={
 'schema':'phase20.r23.native_walkthrough_levelsequence_checksum_snapshot.v1',
 'created_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
 'status':'PASS_THREE_NEW_R22_R23_NATIVE_CINEMATICS_CHECKSUM_SNAPSHOTTED',
 'recorded_ue_sequence_count':len(rows),
 'sequence_assets':rows,
 'total_native_asset_bytes':sum(r['bytes'] for r in rows),
 'source_assets_overwritten':False,
 'original_architecture_modified':False,
 'phase21_furnished_map_modified':False,
 'ue_editor_calls':0,
 'SaveAll':False,
 'user_visible_release':'HOLD_PHYSICAL_NORTH_BODY_AND_BATH_DOOR_AND_BOTH_VISUALS'
}
MANIFEST.write_text(json.dumps(doc,indent=2)+'\n',encoding='utf-8')
print('PHASE20_R23_SEQUENCE_BACKUP '+json.dumps({'status':doc['status'],'files':len(rows),'bytes':doc['total_native_asset_bytes'],'manifest':str(MANIFEST)}))
