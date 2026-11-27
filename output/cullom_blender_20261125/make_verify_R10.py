from pathlib import Path
p=Path(__file__).parent
s=(p/'verify_render_R09.py').read_text(encoding='utf8').replace('delivery_R09','delivery_R10').replace('R09_refinement_receipt','R10_refinement_receipt').replace('R09_reopen_validation','R10_reopen_validation').replace("for k in cams:","for k in ('21_PrimaryShower','07_HallBath'):")
(p/'verify_render_R10.py').write_text(s,encoding='utf8')

