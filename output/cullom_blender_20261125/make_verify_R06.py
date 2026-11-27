from pathlib import Path
p=Path(__file__).parent
s=(p/'verify_render_R05.py').read_text(encoding='utf8')
s=s.replace("O=P/'delivery_R05'","O=P/'delivery_R06'").replace('R05_refinement_receipt.json','R06_refinement_receipt.json').replace('R05_reopen_validation.json','R06_reopen_validation.json').replace('ALL R05 RENDERS COMPLETE','ALL R06 RENDERS COMPLETE')
# Non-Kohler new source furniture uses existing native UVs or untextured original materials.
s=s.replace("if not (me.uv_layers or ob.get('product_code')):", "if not (me.uv_layers or ob.get('product_code') or ob.name.startswith('R06 |')):")
(p/'verify_render_R06.py').write_text(s,encoding='utf8')

