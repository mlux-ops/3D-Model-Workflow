from pathlib import Path
p=Path(__file__).parent
s=(p/'verify_render_R07.py').read_text(encoding='utf8')
s=s.replace("O=P/'delivery_R07'","O=P/'delivery_R08'").replace('R07_refinement_receipt.json','R08_refinement_receipt.json').replace('R07_reopen_validation.json','R08_reopen_validation.json').replace('ALL R07 RENDERS COMPLETE','ALL R08 RENDERS COMPLETE')
s=s.replace("ob.name.startswith('R06 |')","ob.name.startswith(('R06 |','R08 | Dining '))")
(p/'verify_render_R08.py').write_text(s,encoding='utf8')

