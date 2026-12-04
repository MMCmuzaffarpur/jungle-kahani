"""Roz ki 10-20 sec ki 3D Short: kahani -> image -> AI clip -> awaaz -> caption -> music -> YouTube.
  python main_short.py              # asli run
  python main_short.py --no-upload  # banao, upload mat karo
  python main_short.py --test       # offline test (internet/keys nahi chahiye)
"""
import argparse
import datetime as dt
import json
import random
import shutil
import time
from pathlib import Path

from agent import images, music, short_assemble, short_story, tts, video_gen
from agent.config import CONFIG
from agent.util import duration, ffmpeg

ROOT = Path(__file__).resolve().parent
STATE = ROOT / "state"
SHORT = CONFIG["short"]


def load(name, default):
    f = STATE / name
    if not f.exists():
        return default
    return json.loads(f.read_text(encoding="utf-8")) if name.endswith(".json") else f.read_text(encoding="utf-8")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--no-upload", action="store_true")
    a = ap.parse_args()

    stamp = dt.datetime.utcnow().strftime("%Y-%m-%d_%H%M")
    work = ROOT / "output" / f"short_{stamp}"
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    W = str(work)
    STATE.mkdir(exist_ok=True)
    history = load("shorts_history.json", [])
    learnings = load("learnings.txt", "")

    print("[1/6] Script + SEO...")
    sc = short_story.demo_short() if a.test else short_story.generate_short(history, learnings)
    print("      ->", sc["title"], f"({len(sc['shots'])} shots)")

    print("[2/6] Pehle frame ki images (9:16)...")
    seed0 = random.randint(1, 10**6)
    imgs = [images.get_image(s["image_prompt"], seed0 + i, f"{W}/img{i}.png", offline=a.test,
                             size=SHORT["image_size"], strict=True)
            for i, s in enumerate(sc["shots"])]

    print("[3/6] Hindi awaaz...")
    voice = random.choice(CONFIG["voices"])
    auds = []
    for i, s in enumerate(sc["shots"]):
        if a.test:
            auds.append(tts.fake_speak(s["narration"], f"{W}/a{i}.wav"))
        else:
            auds.append(tts.speak(s["narration"], voice, CONFIG["tts_rate"], f"{W}/a{i}.mp3"))

    print("[4/6] AI clips (asli movement)...")
    clips, used = [], []
    order = ["kenburns"] if a.test else None
    for i, s in enumerate(sc["shots"]):
        path, prov = video_gen.make_clip(imgs[i], s["motion_prompt"], f"{W}/clip{i}.mp4", seed0 + i, order)
        clips.append(path)
        used.append(prov)
    if all(p == "kenburns" for p in used) and not a.test:
        print("      !!! SAARE clips sirf tasveer-zoom hain (AI video nahi bani). FAL_KEY ya HF_TOKEN check karo.")

    print("[5/6] Jodna: caption + awaaz + music...")
    shots = []
    for i, s in enumerate(sc["shots"]):
        out = f"{W}/shot{i}.mp4"
        short_assemble.build_shot(clips[i], auds[i], s["narration"] if not a.test else "Chintu aur Gajju", out, W, i)
        shots.append(out)
    raw = short_assemble.concat(shots, f"{W}/short_raw.mp4", W)
    final = f"{W}/short.mp4"
    music.add_music(raw, music.pick_track(W), final, vol=0.10)
    length = duration(final)
    print(f"      final: {length:.1f} sec")

    result = {"date": stamp, "title": sc["title"], "seconds": round(length, 1), "providers": used, "video_id": None}
    if a.no_upload or a.test:
        print("[6/6] Upload skip.")
    else:
        print("[6/6] YouTube upload...")
        from agent import upload_youtube as yt
        result["video_id"] = yt.upload(final, sc["title"], sc["description"], sc["tags"], None, True)
        print("      OK https://www.youtube.com/watch?v=" + result["video_id"])
        history.append({"date": stamp, "title": sc["title"], "video_id": result["video_id"], "providers": used})
        (STATE / "shorts_history.json").write_text(json.dumps(history, ensure_ascii=False, indent=1), encoding="utf-8")
    (work / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Ho gaya:", json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
