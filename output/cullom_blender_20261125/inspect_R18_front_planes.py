import bpy,json,pathlib,numpy as np
P=pathlib.Path(__file__).resolve().parent;Q=json.load(open(P/'delivery_CONTEXT_R01'/'CONTEXT_GEOMETRY_R01.json'));S=next(s for s in bpy.data.scenes if s.get('revision')=='BL-R18-CTX-R06');root=next(c for c in S.collection.children if c.name.startswith('10 | Neighborhood'));base={r['id']:r for r in Q['buildings']};byid={o['source_id']:o for o in root.all_objects if o.get('source_id') is not None};old=(P/'build_context_R15.py').read_text();FT=.3048;exec(old[old.index('def front_dir('):old.index('def facade_groups(')]);exec(old[old.index('def facade_groups('):old.index('# Solid architectural detail boxes')])
for i in [569016,569077,567176,567189]:
 gs=facade_groups(byid[i],front_dir(base[i]));print(i,[(g['a'].tolist(),g['n'].tolist(),g['lo'],g['hi'],g['front']) for g in gs])

