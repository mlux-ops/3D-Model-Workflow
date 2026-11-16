"""Convert only completed final R05/R06 native Unreal masters to CFR 23fps.

Never modify R01 masters or original owner route JSONs. Runs as a foreground
shell session, independent of the native editor tick renderer.
"""
import datetime,html,json,time
from pathlib import Path
from phase20_convert_owner_23fps import VIDEOS,convert_one
from wieland_paths import safe_name

ROOT=Path(__file__).resolve().parent.parent
DEST=ROOT/'delivery'
NAMES=('R05 North Triplex Basement First Second Bathroom Focus',
       'Third Fourth Roof Smooth R06 Bathroom Focus')
STATUS=DEST/'final_R05_R06_23fps_status.json'
PAGE=DEST/'OWNER_FINAL_R05_R06_23FPS_VIDEO_PLAYER.html'

def page():
    cards=[]
    for name in NAMES:
        stem=safe_name(name)
        film=VIDEOS/(stem+'_23fps.mp4')
        receipt=VIDEOS/(stem+'_23fps.json')
        heading=html.escape(name)
        if film.is_file() and receipt.is_file():
            data=json.loads(receipt.read_text(encoding='utf-8'))
            cards.append('<section><h2>'+heading+'</h2><video controls playsinline preload="metadata" src="video_paths/'+html.escape(film.name,quote=True)+'"></video><p>Full HD · H.264 · constant 23 fps · '+str(round(data['duration_seconds'],1))+' s</p></section>')
        else:
            cards.append('<section><h2>'+heading+'</h2><p>Native render or 23 fps conversion is not yet complete.</p></section>')
    PAGE.write_text('<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>1529 Wieland Corrected Walkthroughs</title><style>body{font:16px/1.5 system-ui;background:#121820;color:#f0f4f8;max-width:1260px;margin:30px auto;padding:0 18px}section{padding:22px;border:1px solid #40505e;margin:22px 0;border-radius:7px}video{width:100%;max-width:1120px;aspect-ratio:16/9;background:black}p{color:#b9c8d4}a{color:#93cdff}</style></head><body><h1>1529 N. Wieland — Revised Connected Walkthroughs</h1><p>North triplex: Basement recreation/laundry → First → Second; south penthouse: Third → Fourth → Roof. Corrected mirrored stairs, gradual bathroom fixture viewing and 4-inch trimless lighting model. Final acceptance requires rendered stair visual review.</p>'+''.join(cards)+'<p><a href="OWNER_R01_DIAGNOSTIC_REVIEW.html">Earlier R01 diagnostic films and stair failures</a></p></body></html>',encoding='utf-8')

def main():
    state={'active':True,'ready':[],'waiting':list(NAMES),'started':datetime.datetime.now().astimezone().isoformat()}
    PAGE.parent.mkdir(parents=True,exist_ok=True)
    page()
    STATUS.write_text(json.dumps(state,indent=2),encoding='utf-8')
    end=time.monotonic()+10800
    while time.monotonic()<end:
        for name in NAMES:
            if name in state['ready']:continue
            stem=safe_name(name)
            if not (VIDEOS/(stem+'.mp4')).is_file() or not (VIDEOS/(stem+'.json')).is_file():continue
            state['step']='Converting '+name
            STATUS.write_text(json.dumps(state,indent=2),encoding='utf-8')
            result=convert_one(name)
            if result:
                state['ready'].append(name)
                state['waiting']=[x for x in NAMES if x not in state['ready']]
                STATUS.write_text(json.dumps(state,indent=2),encoding='utf-8')
                page()
        if len(state['ready'])==len(NAMES):
            state.update(active=False,finished=datetime.datetime.now().astimezone().isoformat(),step='Completed')
            STATUS.write_text(json.dumps(state,indent=2),encoding='utf-8')
            return
        time.sleep(12)
    state.update(active=False,error='Native videos have not completed in monitor window; do not restart UE')
    STATUS.write_text(json.dumps(state,indent=2),encoding='utf-8')

if __name__=='__main__':main()
