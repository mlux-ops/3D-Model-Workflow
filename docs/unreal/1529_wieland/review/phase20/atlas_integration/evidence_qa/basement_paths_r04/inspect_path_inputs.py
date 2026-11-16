"""Read-only inventory of the owner's route plans, Phase11 maps and stair probes.

No Unreal import or editor interaction. Outputs concise metadata to stdout only.
"""
from collections import Counter
from pathlib import Path
import json

HERE = Path(__file__).resolve().parent
BASE = HERE.parents[4]
SNAPSHOT = HERE.parents[1] / "ue_snapshot_20261115.json"
print('BASE', BASE)

files = [
    'owner_review/paths/Basement Tour.json',
    'owner_review/paths/First Floor.json',
    'owner_review/paths/Second Floor.json',
    'owner_review/paths/Basement First Second Smooth R01.json',
    'owner_review/paths/Basement First Second Smooth R02.json',
    'review/phase11/paths/map_L.json',
    'review/phase11/paths/map_1.json',
    'review/phase11/paths/map_2.json',
    'review/phase11/paths/map_R.json',
    'review/phase11/paths/triplex_legs.json',
    'review/phase11/paths/triplex_route.json',
    'review/phase11/paths/triplex_probe.json',
]
for rel in files:
    data = json.loads((BASE / rel).read_text(encoding='utf-8'))
    print('\nFILE', rel, 'keys', list(data) if isinstance(data, dict) else type(data).__name__)
    if isinstance(data, dict) and 'points' in data:
        pts=data['points']; print(' count',len(pts));print(' first',pts[:2]);print(' last',pts[-2:]);
        if pts and isinstance(pts[0],dict):
            print(' plan counts',Counter(p.get('plan') for p in pts))
            print(' points with special looks',[(i,p.get('plan'),p.get('x_cm'),p.get('y_cm'),p.get('z_cm'),p.get('pause_s'),p.get('look')) for i,p in enumerate(pts) if p.get('look',{}).get('mode','forward')!='forward'][:22]);
            print(' party x',min(p['x_cm'] for p in pts),max(p['x_cm'] for p in pts))
        else:
            print(' all sample',pts[:4]);
    elif isinstance(data,dict) and 'legs' in data:
        print(' leg count',len(data['legs']),'legs summary',[(list(l),len(next(iter(l.values())))) for l in data['legs']])
    elif isinstance(data,dict):
        print(' entry types',[(k,type(v).__name__,(list(v)[:9] if isinstance(v,dict) else len(v) if hasattr(v,'__len__') else v)) for k,v in list(data.items())[:15]])

snap = json.loads(SNAPSHOT.read_text(encoding='utf-8'))
interesting = ['cabinet','laundry','washer','dryer','millwork','rec room','rec_room','basement','utility','recreation','family_room']
for term in interesting:
    entries=[(a['label'],[round(v,1) for v in a.get('loc',[])],a.get('path','')[-120:]) for a in snap.get('actors',[]) if term in a.get('label','').lower()]
    print('\nACTORS',term,len(entries), entries[:18])
