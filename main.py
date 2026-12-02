"""Roz ka poora pipeline.
  python main.py                 # asli run (story -> video -> shorts/reels -> upload)
  python main.py --no-upload     # sab banao, upload mat karo
  python main.py --test          # offline test (LLM/TTS/internet nahi chahiye), chhota video
"""
import argparse
import datetime as dt
import json
import random
import shutil
import traceback
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from agent import animate, images, music, seo, shorts, story as storymod, thumbnail, tts
from agent.config import CONFIG
from agent.util import duration, ffmpeg

ROOT = Path(__file__).resolve().parent
STATE = ROOT / "state"


def load_history():
    f = STATE / "history.json"
    return json.loads(f.read_text(encoding="utf-8")) if f.exists() else []


def load_learnings():
    f = STATE / "learnings.txt"
    return f.read_text(encoding="utf-8") if f.exists() else ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--no-upload", action="store_true")
    ap.add_argument("--minutes", type=int)
    a = ap.parse_args()

    today = dt.date.today().isoformat()
    work = ROOT / "output" / today
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir(parents=True)
    W = str(work)
    STATE.mkdir(exist_ok=True)

    minutes = a.minutes or (1 if a.test else random.choice(CONFIG["durations"]))
    print(f"[1/7] Kahani ban rahi hai ({minutes} min)...")
    st = storymod.demo_story(minutes) if a.test else storymod.generate_story(minutes, load_history(), load_learnings())
    print("      ->", st["title"], f"({len(st['scenes'])} scenes)")
    voice = random.choice(CONFIG["voices"])
    seed0 = random.randint(1, 10**6)

    print("[2/7] Awaaz + tasveerein...")

    def prep(i):
        sc = st["scenes"][i]
        if a.test:
            audio = tts.fake_speak(sc["narration"], f"{W}/a{i:03d}.wav")
        else:
            audio = tts.speak(sc["narration"], voice, CONFIG["tts_rate"], f"{W}/a{i:03d}.mp3")
        img = images.get_image(sc["image_prompt"], seed0 + i, f"{W}/i{i:03d}.png", offline=a.test)
        return audio, img

    with ThreadPoolExecutor(max_workers=1 if a.test else 3) as ex:
        prepped = list(ex.map(prep, range(len(st["scenes"]))))

    print("[3/7] Animation + lip-sync render...")
    scene_files, durs = [], []
    for i, (audio, img) in enumerate(prepped):
        out = f"{W}/s{i:03d}.mp4"
        env = tts.envelope(audio)
        durs.append(animate.render_scene(img, audio, env, i, out, W))
        scene_files.append(out)
        print(f"      scene {i+1}/{len(prepped)} done ({durs[-1]:.0f}s)")

    print("[4/7] Jodna + background music...")
    lst = Path(W) / "list.txt"
    lst.write_text("".join(f"file '{f}'\n" for f in scene_files))
    raw = f"{W}/long_raw.mp4"
    ffmpeg(["-f", "concat", "-safe", "0", "-i", str(lst), "-c", "copy"], raw)
    final = f"{W}/long.mp4"
    music.add_music(raw, music.pick_track(W), final)
    starts, t = [], 0.0
    for d in durs:
        starts.append(t); t += d
    print(f"      final: {duration(final)/60:.1f} min")

    print("[5/7] SEO + thumbnail...")
    if a.test:
        meta = {"title": st["title_en"], "description": "test", "tags": ["test"], "thumb_text": "JUNGLE", "hashtags": []}
    else:
        meta = seo.long_metadata(st, starts, load_learnings())
    thumb = thumbnail.make_thumbnail(f"{W}/i000.png", meta["thumb_text"], f"{W}/thumb.jpg")

    print("[6/7] Shorts + Reels...")
    scenes_t = list(zip(starts, durs))
    jobs = []
    if CONFIG["platforms"]["youtube_shorts"]:
        for s in shorts.plan_segments(scenes_t, CONFIG["shorts_count"], *CONFIG["shorts_len"]):
            jobs.append(("short", s))
    if CONFIG["platforms"]["instagram"] or CONFIG["platforms"]["facebook"]:
        for s in shorts.plan_segments(scenes_t, CONFIG["reels_count"], *CONFIG["reels_len"]):
            jobs.append(("reel", s))
    for _, s in jobs:
        s["text"] = " ".join(x["narration"] for x in st["scenes"][s["first"]: s["last"] + 1])
    if a.test:
        cm = [{"title": f"Clip {i+1}", "caption": "test"} for i in range(len(jobs))]
    else:
        cm = seo.clip_metadata(st, [s for _, s in jobs])
    clips = []
    for n, ((kind, s), m) in enumerate(zip(jobs, cm)):
        p = f"{W}/{kind}_{n+1}.mp4"
        shorts.cut_vertical(final, s, m["title"], p, W)
        clips.append({"kind": kind, "path": p, **m})
        print(f"      {kind} {n+1}: {s['dur']:.0f}s")

    result = {"date": today, "title": st["title"], "minutes": round(duration(final) / 60, 1), "uploads": {}}
    if a.no_upload or a.test:
        print("[7/7] Upload skip (--no-upload/--test).")
    else:
        print("[7/7] Upload...")
        P = CONFIG["platforms"]
        def attempt(name, fn):
            try:
                result["uploads"][name] = fn()
                print(f"      {name}: OK {result['uploads'][name]}")
            except Exception:
                result["uploads"][name] = "FAILED"
                print(f"      {name}: FAILED\n{traceback.format_exc()[-600:]}")
        if P["youtube"]:
            from agent import upload_youtube as yt
            attempt("youtube_long", lambda: yt.upload(final, meta["title"], meta["description"], meta["tags"], thumb))
            for n, c in enumerate(x for x in clips if x["kind"] == "short"):
                attempt(f"youtube_short_{n+1}", lambda c=c: yt.upload(
                    c["path"], c["title"], c["caption"] + "\n" + " ".join(meta["hashtags"]), meta["tags"][:10], None, True))
        from agent import upload_meta as meta_up
        for n, c in enumerate(x for x in clips if x["kind"] == "reel"):
            if P["instagram"]:
                attempt(f"instagram_reel_{n+1}", lambda c=c: meta_up.instagram_reel(c["path"], c["caption"]))
            if P["facebook"]:
                attempt(f"facebook_reel_{n+1}", lambda c=c: meta_up.facebook_reel(c["path"], c["caption"]))

    if not a.test:
        h = load_history()
        h.append({"date": today, "title": st["title"], "minutes": result["minutes"], "uploads": result["uploads"]})
        (STATE / "history.json").write_text(json.dumps(h, ensure_ascii=False, indent=1), encoding="utf-8")
    (work / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    print("Ho gaya:", json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
