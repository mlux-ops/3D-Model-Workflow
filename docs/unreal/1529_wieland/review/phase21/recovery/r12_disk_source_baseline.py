from pathlib import Path
import json,hashlib,datetime
root=Path(r'D:\Unreal_Engine_Projects\Wieland1527 5.9\Content')
paths=[
 'Wieland1529/L_Site_M4.umap',
 'Wieland1529/Interiors/Levels/L_W1529_NorthTriplex.umap',
 'Wieland1529/Interiors/Levels/L_W1529_SouthTriplex.umap',
 'Wieland1529/Interiors/Levels/L_W1529_NorthPenthouse.umap',
 'Wieland1529/Interiors/Levels/L_W1529_SouthPenthouse.umap',
 'Wieland1529/Furnishing/Phase21/L_W1529_Phase21_Furnished.umap',
 'Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_NorthTriplex_P21.umap',
 'Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_SouthTriplex_P21.umap',
 'Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_NorthPenthouse_P21.umap',
 'Wieland1529/Furnishing/Phase21/InteriorCopies/L_W1529_SouthPenthouse_P21.umap',
 'Wieland1529/Lighting/L_Trimless4in_R04.umap',
 'Wieland1529/Vegetation/L_Vegetation.umap',
 'Wieland/R15_Materials/MI_R15_Glass_Blue.uasset',
 'Wieland/R15_Materials/MI_R15_Glass_Clear.uasset',
]
records=[]
for rel in paths:
 f=root/rel
 e=f.exists()
 records.append({"file":rel,"exists":e,"bytes":f.stat().st_size if e else None,
                 "sha256":hashlib.sha256(f.read_bytes()).hexdigest() if e else None,
                 "modified_utc":datetime.datetime.fromtimestamp(f.stat().st_mtime,datetime.timezone.utc).isoformat() if e else None})
d={"schema":"P21.recovery.disk_baseline.v1","utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
"preserve_originals":True,"original_maps_modified_during_capture":False,"unreal_asset_changes_this_operation":False,
"source_of_truth":"on-disk SHA256 before any new recovery duplicate or hide operations",
"assets":records}
out=Path(__file__).with_name("R12_CRASH_RECOVERY_DISK_BASELINE.json")
if out.exists():raise RuntimeError("Refuse overwrite")
out.write_text(json.dumps(d,indent=2)+"\n",encoding="utf-8")
print(out)
for r in records:print("OK" if r["exists"] else "MISSING",r["file"],r["bytes"],r["sha256"][:16] if r["sha256"] else "")
