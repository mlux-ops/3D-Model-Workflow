from pathlib import Path
p=Path(__file__).parent
s=(p/'verify_render_R04.py').read_text(encoding='utf8')
s=s.replace("O=P/'delivery_R04'","O=P/'delivery_R05'").replace("(O/'phase1_schematic_geometry.json')","(P/'delivery_R04'/'phase1_schematic_geometry.json')").replace("(O/'R04_build_receipt.json')","(P/'delivery_R04'/'R04_build_receipt.json')")
s=s.replace("S=bpy.data.scenes[R['new_scene']];L=bpy.data.scenes[R['legacy_scene']]","N=json.loads((O/'R05_refinement_receipt.json').read_text()); R.update(file=N['file'],sha256=N['sha256'],cameras=N['cameras']); S=bpy.data.scenes[N['scene']];L=bpy.data.scenes[N['legacy']]")
s=s.replace('R04_reopen_validation.json','R05_reopen_validation.json').replace('ALL R04 RENDERS COMPLETE','ALL R05 RENDERS COMPLETE')
(p/'verify_render_R05.py').write_text(s,encoding='utf8')

