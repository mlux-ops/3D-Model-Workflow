"""Generate a local, read-only HTML player for existing 23fps owner videos."""
import html
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DELIVERY = ROOT / "delivery"
OUTPUT = DELIVERY / "OWNER_23FPS_VIDEO_PLAYER.html"
ORDER = ("Grade Level", "Roof Deck", "Basement Tour", "First Floor",
         "Second Floor", "Third Floor", "Fourth Floor")

def main():
    manifest = DELIVERY / "owner_videos_23fps_manifest.json"
    data = json.loads(manifest.read_text(encoding="utf-8")) if manifest.exists() else {}
    records = {row["name"]: row for row in data.get("completed", [])}
    cards = []
    for name in ORDER:
        escaped = html.escape(name)
        clip = records.get(name)
        if clip:
            local = Path(clip["delivery_path"])
            if not local.exists():
                raise RuntimeError(f"Manifest references missing video: {local}")
            relative = html.escape("video_paths/" + local.name, quote=True)
            seconds = float(clip["duration_seconds"])
            cards.append(f'''
                <article class="clip">
                    <div class="cliphead"><h2>{escaped}</h2><span class="status ready">Ready · 23 fps</span></div>
                    <video controls playsinline preload="metadata" src="{relative}" aria-label="{escaped} video"></video>
                    <div class="metadata">1920 × 1080 · {seconds:.1f} seconds · {clip["frames"]} frames · H.264</div>
                </article>''')
        else:
            refused = name in ("Second Floor", "Fourth Floor")
            if name == "Second Floor":
                description = ("Original path refused at segments 33–34 and 43–44: "
                               "both cross a parametric shower fixture. Owner revision "
                               "required; original path preserved.")
            elif name == "Fourth Floor":
                description = ("Original path refused at segment 66–67: "
                               "crosses duplex primary shower glass at approximately "
                               "(-274, -1141, 1339) cm. Owner revision required; "
                               "original path preserved.")
            else:
                description = "Rendering or converting from Unreal Engine 5.9."
            status = "Path blocked" if refused else "Pending"
            cards.append(f'''
                <article class="clip pending">
                    <div class="cliphead"><h2>{escaped}</h2><span class="status"> {status} </span></div>
                    <p>{html.escape(description)}</p>
                </article>''')
    cards_html = "\n".join(cards)
    page = f'''<!doctype html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>1529 Wieland · Owner Video Review · 23 FPS</title>
<style>
:root {{color-scheme:dark; font:15px/1.5 "Segoe UI",Arial,sans-serif}}
* {{box-sizing:border-box}}
body {{background:#11151a;color:#e9edf0;max-width:1480px;padding:32px;margin:auto}}
header {{border-bottom:1px solid #414b54;padding-bottom:22px;margin-bottom:24px}}
h1 {{font-size:clamp(1.7rem,3vw,2.6rem);margin:0 0 8px;font-weight:600;letter-spacing:-.03em}}
header p {{color:#aeb9c0;max-width:840px;margin:0}}
.grid {{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,460px),1fr));gap:20px}}
.clip {{background:#1c2229;border:1px solid #334049;border-radius:13px;overflow:hidden}}
.cliphead {{display:flex;align-items:center;justify-content:space-between;gap:16px;padding:14px 16px}}
.clip h2 {{font-size:1.05rem;font-weight:600;margin:0}}
.status {{font-size:.75rem;color:#c6ced4;white-space:nowrap}}
.status.ready {{color:#9ccab7}}
video {{width:100%;aspect-ratio:16 / 9;display:block;background:#060709}}
.metadata {{padding:10px 16px 14px;color:#aeb9c0;font-size:.85rem}}
.pending {{min-height:190px;display:flex;flex-direction:column}}
.pending p {{margin:10px 16px 20px;color:#9eabb5}}
.gallery {{margin-top:28px;padding-top:18px;border-top:1px solid #414b54}}
.gallery a {{color:#b8d4e9;margin-right:20px;display:inline-block;line-height:2}}
footer {{color:#8e9ba5;margin-top:30px;font-size:.85rem}}
</style></head><body>
<header><h1>1529 N. Wieland · Video Review</h1>
<p>Full HD H.264 delivery videos · constant 23 fps · the original camera paths and walking durations are preserved. Unreal's 30 fps native masters remain separately available. These are local preview files; the final r3 package remains on hold until the blocked Second Floor and Fourth Floor routes are corrected by the owner.</p></header>
<section class="grid">{cards_html}</section>
<section class="gallery"><h2>Latest Phase 20 stills</h2>
<a href="../review/phase20/final_extension/OWNER_PHASE20_STILLS_20261115.jpg">Six-view still sheet</a>
<a href="../review/phase20/final_extension/OWNER_D1_SKYLINE_20261115.jpg">D1 skyline panorama</a>
<a href="../review/phase20/final_extension/OWNER_D1S_SKYLINE_20261115.jpg">D1S skyline panorama</a>
<a href="../review/phase20/final_extension/OWNER_VIDEO_FRAMES_PREVIEW_WITH_THIRD_FLOOR_20261115.jpg">Walkthrough frame previews</a>
</section>
<footer>Local internal review only. Open this file from its original delivery folder so the relative MP4 and image paths resolve. The Google Drive r3 release is a separate packaging step.</footer>
</body></html>'''
    OUTPUT.write_text(page, encoding="utf-8")
    print(json.dumps({"player":str(OUTPUT),"ready":list(records),"pending":[x for x in ORDER if x not in records],
                      "bytes":OUTPUT.stat().st_size},indent=2))

if __name__ == "__main__":
    main()
