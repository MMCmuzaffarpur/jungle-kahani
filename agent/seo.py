"""Title, description, tags, hashtags, thumbnail text, aur shorts/reels ke captions."""
from .config import CONFIG
from .llm import ask_json


def fmt_ts(sec: float) -> str:
    sec = int(sec)
    h, m, s = sec // 3600, (sec % 3600) // 60, sec % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m:02d}:{s:02d}"


def chapters(story: dict, starts: list) -> str:
    """YouTube chapters: pehla 00:00 hona zaroori, kam se kam 3, har ek 10s+."""
    k = max(1, -(-len(starts) // 8))
    lines = [f"{fmt_ts(starts[i])} {story['scenes'][i]['heading']}" for i in range(0, len(starts), k)]
    return "\n".join(lines) if len(lines) >= 3 else ""


def long_metadata(story: dict, starts: list, learnings: str = "") -> dict:
    kids = "ye bachchon ke liye hai" if CONFIG["made_for_kids"] else ""
    m = ask_json(f"""
YouTube SEO expert ban kar is bachchon ki kahani ka metadata banao. Channel: {CONFIG['channel_name']}. {kids}
Kahani: {story['title']} / {story['title_en']}. Seekh: {story['moral']}. Length ~{story['minutes']} min.
Seekhi hui baatein: {learnings or 'koi nahi'}
Rules: title max 65 characters, curiosity + keyword (jaise "Hindi Kahani", "Moral Story", "Kids"), clickbait jhootha nahi.
JSON: {{"title":"...", "intro":"Hindi mein 3-4 line description (keywords naturally)", "tags":["15-20 tags Hindi+English"],
"hashtags":["#HindiKahani","#KidsStories","#MoralStories"], "thumb_text":"2-3 shabd bade akshron ke liye (Hindi)"}}""")
    tags, total = [], 0
    for t in m["tags"]:
        if total + len(t) + 1 > 450:
            break
        tags.append(t.replace("<", "").replace(">", ""))
        total += len(t) + 1
    ch = chapters(story, starts)
    desc = (
        f"{m['intro']}\n\n"
        + (f"⏱ Chapters\n{ch}\n\n" if ch else "")
        + f"📖 Seekh: {story['moral']}\n\n"
        f"🔔 {CONFIG['channel_name']} ko subscribe karo - roz ek nayi jungle kahani!\n\n"
        + " ".join(m["hashtags"][:3])
    )
    return {"title": m["title"][:95], "description": desc[:4900], "tags": tags,
            "thumb_text": m["thumb_text"], "hashtags": m["hashtags"][:3]}


def clip_metadata(story: dict, clips: list) -> list:
    """clips: [{'text': narration}] -> [{'title','caption'}]"""
    items = [{"i": i, "text": c["text"][:400]} for i, c in enumerate(clips)]
    res = ask_json(f"""
Bachchon ke Shorts/Reels ke liye har clip ka catchy Hindi title (max 55 chars, emoji ok) aur caption (1-2 line + 5 hashtags) do.
Kahani: {story['title']}. Clips: {items}
JSON: {{"clips":[{{"title":"...","caption":"..."}}]}}""")
    out = res["clips"]
    while len(out) < len(clips):
        out.append({"title": story["title"], "caption": f"{story['title']} #HindiKahani #KidsStories"})
    return out[:len(clips)]
