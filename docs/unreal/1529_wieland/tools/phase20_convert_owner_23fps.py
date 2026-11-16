"""Produce 23-fps Full HD delivery MP4s from completed native 30-fps masters.

The master movies, Unreal frame sequences, path JSONs, and original timing
are left unchanged. Only completed videos with a matching native receipt
are converted; a currently rendering movie is skipped.
"""
import datetime
import hashlib
import json
import subprocess
from pathlib import Path

from wieland_paths import FFMPEG, safe_name

ROOT = Path(__file__).resolve().parent.parent
VIDEOS = ROOT / "delivery" / "video_paths"
MANIFEST = ROOT / "delivery" / "owner_videos_23fps_manifest.json"
ORDER = (
    "Grade Level", "Roof Deck", "Basement Tour", "First Floor",
    "Second Floor", "Third Floor", "Fourth Floor",
)
FFMPEG_EXE = FFMPEG + "ffmpeg.exe"
FFPROBE_EXE = FFMPEG + "ffprobe.exe"


def sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def probe(path):
    proc = subprocess.run(
        [FFPROBE_EXE, "-v", "error", "-count_frames", "-select_streams", "v:0",
         "-show_entries",
         "stream=codec_name,width,height,avg_frame_rate,nb_read_frames,duration",
         "-of", "json", str(path)],
        capture_output=True, text=True, check=True, timeout=120,
    )
    streams = json.loads(proc.stdout).get("streams", [])
    if len(streams) != 1:
        raise RuntimeError(f"Expected one video stream: {path}")
    return streams[0]


def require_stream(stream, fps, frames=None):
    if (stream.get("codec_name") != "h264"
            or stream.get("width") != 1920
            or stream.get("height") != 1080
            or stream.get("avg_frame_rate") != f"{fps}/1"):
        raise RuntimeError(f"Unexpected video codec, size, or frame rate: {stream}")
    if frames is not None and int(stream.get("nb_read_frames", -1)) != frames:
        raise RuntimeError(f"Video frame count differs from source receipt: {stream}")


def convert_one(name):
    stem = safe_name(name)
    source = VIDEOS / f"{stem}.mp4"
    source_receipt = VIDEOS / f"{stem}.json"
    output = VIDEOS / f"{stem}_23fps.mp4"
    receipt = VIDEOS / f"{stem}_23fps.json"
    temp = VIDEOS / f"{stem}_23fps.part.mp4"
    if not source.exists() or not source_receipt.exists():
        return None
    meta = json.loads(source_receipt.read_text(encoding="utf-8"))
    if (meta.get("name") != name or meta.get("fps") != 30
            or meta.get("resolution") != [1920, 1080]
            or meta.get("frames") != meta.get("frames_rendered")
            or meta.get("frames") != meta.get("planned_frames")):
        raise RuntimeError(f"Native 30-fps render receipt incomplete: {name}")
    src_info = probe(source)
    require_stream(src_info, 30, meta["frames"])
    input_hash = sha256(source)
    if output.exists():
        if not receipt.exists():
            raise RuntimeError(f"23-fps video has no matching delivery receipt: {output}")
        saved = json.loads(receipt.read_text(encoding="utf-8"))
        if saved.get("source_sha256") != input_hash or saved.get("sha256") != sha256(output):
            raise RuntimeError(f"Existing 23-fps delivery file differs: {name}")
        require_stream(probe(output), 23, saved["frames"])
        return saved
    if temp.exists():
        raise RuntimeError(f"Previous temporary conversion must be reviewed: {temp}")

    command = [
        FFMPEG_EXE, "-nostdin", "-hide_banner", "-loglevel", "error",
        "-n", "-i", str(source),
        "-vf", "fps=23", "-fps_mode", "cfr",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "18",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        "-threads", "2", "-filter_threads", "1",
        "-an", str(temp)
    ]
    try:
        subprocess.run(command, check=True, capture_output=True,
                       text=True, timeout=600)
        target = probe(temp)
        require_stream(target, 23)
        native_seconds = meta["frames"] / 30.0
        frames23 = int(target["nb_read_frames"])
        delivered_seconds = frames23 / 23.0
        if abs(native_seconds - delivered_seconds) > 1 / 23 + 0.002:
            raise RuntimeError(
                f"Path duration changed more than one 23fps frame: {name}"
            )
        temp.replace(output)
    except Exception:
        # Do not delete a partial conversion. Keep for investigation.
        raise

    result = {
        "name": name,
        "source_path": str(source),
        "source_sha256": input_hash,
        "source_fps": 30,
        "source_frames": meta["frames"],
        "source_path_sha256": meta["path_sha256"],
        "source_duration_seconds": round(meta["frames"] / 30, 6),
        "delivery_path": str(output),
        "sha256": sha256(output),
        "fps": 23,
        "frames": frames23,
        "duration_seconds": round(delivered_seconds, 6),
        "resolution": [1920, 1080],
        "codec": "h264",
        "conversion": "CFR fps=23 with original duration and path timing preserved",
        "converted_at": datetime.datetime.now().astimezone().isoformat(),
    }
    receipt.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(f"{name}: {meta['frames']} native frames -> {frames23} at 23 fps")
    return result


def main():
    existing = []
    missing = []
    for name in ORDER:
        result = convert_one(name)
        if result is None:
            missing.append(name)
        else:
            existing.append(result)
            MANIFEST.write_text(
                json.dumps({"target_fps": 23, "resolution": [1920, 1080],
                            "completed": existing, "pending": [x for x in ORDER
                                                                if x not in {y['name'] for y in existing}]},
                           indent=2), encoding="utf-8"
            )
    print(json.dumps({"completed": [x["name"] for x in existing],
                      "pending": missing,
                      "manifest": str(MANIFEST)}, indent=2))


if __name__ == "__main__":
    main()
