"""Convert completed continuous walkthroughs to 23-fps MP4 and build local player."""
import datetime
import html
import json
import time
from pathlib import Path

from phase20_convert_owner_23fps import VIDEOS, convert_one
from wieland_paths import safe_name

ROOT=Path(__file__).resolve().parent.parent
DEST=ROOT/"delivery"
NAMES=("Basement First Second Smooth R01","Third Fourth Roof Smooth R01")
STATUS=DEST/"connected_videos_23fps_status.json"
PAGE=DEST/"OWNER_CONNECTED_23FPS_VIDEO_PLAYER.html"

def page():
    rows=[]
    for name in NAMES:
        stem=safe_name(name)
        mp4=VIDEOS/(stem+"_23fps.mp4")
        receipt=VIDEOS/(stem+"_23fps.json")
        label=html.escape(name)
        if mp4.exists() and receipt.exists():
            data=json.loads(receipt.read_text(encoding="utf-8"))
            duration=data["duration_seconds"]
            rows.append(
                '<article><h2>'+label+'</h2>'
                '<video controls playsinline preload="metadata" '
                'src="video_paths/'+html.escape(mp4.name,quote=True)+'"></video>'
                '<p>1920 × 1080 · 23 fps · '+f'{duration:.1f}'+' seconds</p></article>'
            )
        else:
            rows.append('<article><h2>'+label+'</h2><p>Native render or 23 fps conversion pending.</p></article>')
    PAGE.write_text("""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>1529 Wieland · Connected walkthroughs</title>
<style>body{margin:auto;padding:35px;max-width:1320px;font:15px/1.5 Segoe UI,Arial;background:#101317;color:#eee}
header{border-bottom:1px solid #444;margin-bottom:25px}h1{font-size:28px}h2{font-size:18px}
main{display:grid;grid-template-columns:repeat(auto-fit,minmax(420px,1fr));gap:22px}
article{border:1px solid #39404a;padding:20px;border-radius:12px;background:#1c2128}video{width:100%;aspect-ratio:16/9;background:black}
a{color:#bcdaf5}p{color:#b6c1ca}</style></head><body>
<header><h1>Continuous architectural walkthroughs</h1><p>Basement → First → Second and Third → Fourth → Roof Deck. Smooth camera turns, original routes retained, roof-deck obstructing tree removed. Delivery: Full HD H.264 at 23 fps.</p></header>
<main>"""+''.join(rows)+"""</main><p>Earlier individual videos:
<a href="OWNER_23FPS_VIDEO_PLAYER.html">Previous 23 fps review player</a></p></body></html>""",encoding="utf-8")

def run():
    state={"active":True,"started":datetime.datetime.now().astimezone().isoformat(),"ready":[],"waiting":list(NAMES)}
    DEST.mkdir(parents=True,exist_ok=True)
    STATUS.write_text(json.dumps(state,indent=2),encoding="utf-8")
    page()
    limit=time.monotonic()+2400
    while time.monotonic()<limit:
        for name in NAMES:
            if name in state["ready"]:continue
            native=VIDEOS/(safe_name(name)+".mp4")
            meta=VIDEOS/(safe_name(name)+".json")
            if not native.exists() or not meta.exists():continue
            state["step"]="Converting "+name
            STATUS.write_text(json.dumps(state,indent=2),encoding="utf-8")
            result=convert_one(name)
            if result:
                state["ready"].append(name)
                state["waiting"]=[x for x in NAMES if x not in state["ready"]]
                STATUS.write_text(json.dumps(state,indent=2),encoding="utf-8")
                page()
        if len(state["ready"])==len(NAMES):
            state.update(active=False,finished=datetime.datetime.now().astimezone().isoformat(),step="Completed")
            STATUS.write_text(json.dumps(state,indent=2),encoding="utf-8")
            return
        time.sleep(10)
    state.update(active=False,error="One or more Unreal native videos did not complete in monitoring window")
    STATUS.write_text(json.dumps(state,indent=2),encoding="utf-8")

if __name__=="__main__":
    run()
