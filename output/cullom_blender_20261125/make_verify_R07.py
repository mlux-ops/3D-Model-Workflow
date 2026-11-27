from pathlib import Path
p=Path(__file__).parent
s=(p/'verify_render_R06.py').read_text(encoding='utf8')
s=s.replace("O=P/'delivery_R06'","O=P/'delivery_R07'").replace('R06_refinement_receipt.json','R07_refinement_receipt.json').replace('R06_reopen_validation.json','R07_reopen_validation.json').replace('ALL R06 RENDERS COMPLETE','ALL R07 RENDERS COMPLETE')
# Handle the new rear flight in first-floor cutaway.
s=s.replace("c.hide_render=not c.name.startswith({'LL':'LL to 1F','1F':'1F to 2F','2F':'2F to roof'}[focus])","c.hide_render=not (c.name.startswith({'LL':'LL to 1F','1F':'1F to 2F','2F':'2F to roof'}[focus]) or (focus=='1F' and c.name.startswith('R07 | Rear stair')))")
(p/'verify_render_R07.py').write_text(s,encoding='utf8')

