"""Roz nayi jungle kahani: pehle outline, phir scene-by-scene Hindi narration + image prompts."""
from .config import CONFIG
from .llm import ask_json


def _as_list(res):
    if isinstance(res, list):
        return res
    if isinstance(res, dict):
        for v in res.values():
            if isinstance(v, list):
                return v
    return []


def generate_story(minutes: int, history: list, learnings: str = "") -> dict:
    n = max(4, round(minutes * 60 / CONFIG["seconds_per_scene"]))
    past = "; ".join(h["title"] for h in history[-40:]) or "koi nahi"
    outline = ask_json(f"""
Tum bachchon (age 3-8) ki jungle kahaniyon ke best writer ho. {CONFIG['language']} mein ek bilkul NAYI kahani ka outline banao.
Pehle ki kahaniyan (inhe repeat mat karo): {past}
Channel se seekhi baatein (agar hon): {learnings or 'abhi koi nahi'}

Rules: jaanwar kirdaar, ek saaf seekh (moral: dosti, imaandari, mehnat, sharing, bahaduri...), hasi + thoda romanch, darawna kuch nahi.
Exactly {n} scenes hon. JSON do:
{{
 "title": "kahani ka chhota Hindi title",
 "title_en": "English title",
 "moral": "ek line ki seekh (Hindi)",
 "characters": [{{"name":"...", "look":"English mein visual description: animal, colors, clothes, size"}}],
 "scenes": [{{"heading":"2-4 shabd ka Hindi heading", "beat":"is scene mein kya hota hai (1-2 line, Hindi)"}}]
}}""")
    if isinstance(outline, list):
        outline = outline[0] if outline and isinstance(outline[0], dict) else {}
    outline.setdefault("title", "Jungle Kahani")
    outline.setdefault("title_en", "Jungle Story")
    outline.setdefault("moral", "Dosti sabse badi taakat hai.")
    if not isinstance(outline.get("characters"), list):
    outline["characters"] = []

if not isinstance(outline.get("scenes"), list):
    raise RuntimeError("Gemini ne valid scenes generate nahi kiye")

if len(outline["scenes"]) < n:
    raise RuntimeError(
        f"Gemini ne {n} scenes ke badle "
        f"{len(outline['scenes'])} scenes diye"
    )

    chars = "; ".join(
        f"{c.get('name', '')} = {c.get('look', '')}"
        for c in outline.get("characters", []) if isinstance(c, dict)
    )
    scenes = []
    for k, s in enumerate(_as_list(outline.get("scenes", []))[:n]):
        if not isinstance(s, dict):
            s = {"heading": f"Scene {k + 1}", "beat": str(s)}
        s.setdefault("heading", f"Scene {k + 1}")
        s.setdefault("beat", "")
        scenes.append(s)

    out, prev_tail = [], ""
    batch = 5
    for i in range(0, len(scenes), batch):
        part = scenes[i:i + batch]
        last_note = ""
        if i + batch >= len(scenes):
            last_note = "Aakhri scene mein seekh bhi bolo: " + outline["moral"]
        res = ask_json(f"""
Kahani: {outline['title']}. Kirdaar looks: {chars}
Pichla hissa khatam hua yahan: "{prev_tail}"
Ab ye scenes likho (scene number {i + 1} se). Har scene ka narration {CONFIG['language']} (Devanagari) mein, simple bol-chaal ki bhasha,
LAGBHAG 105-120 shabd (ek scene ~45 sec bolne layak), sunne mein maza aaye, chhote vaakya, kuch sawaal bachchon se.
{last_note}
Har scene ke liye "image_prompt" English mein do: wohi kirdaar looks yaad rakh kar, setting + action + emotion, 1-2 sentence.
Scenes: {part}
JSON do: {{"scenes":[{{"narration":"...", "image_prompt":"..."}}]}}""")
        items = _as_list(res)
        for s, meta in zip(items, part):
            if not isinstance(s, dict):
                s = {"narration": str(s)}
            s.setdefault("narration", meta.get("beat", ""))
            s.setdefault("image_prompt", meta.get("beat", "") or "cute jungle animals")
            s["heading"] = meta["heading"]
            out.append(s)
        if out:
            prev_tail = out[-1]["narration"][-200:]
    outline["scenes"] = out
    outline["minutes"] = minutes
    return outline


def demo_story(minutes: int = 1) -> dict:
    """Offline test ke liye (LLM nahi chahiye)."""
    scenes = []
    for i, (h, t) in enumerate([
        ("Jungle ki subah", "Once upon a time, in a green jungle, little monkey Chintu woke up with the sun."),
        ("Nayi dosti", "He met a shy baby elephant named Gajju who had lost his way near the river."),
        ("Nadi ka safar", "Together they crossed the river by building a bridge from big leaves and strong vines."),
        ("Seekh", "And they learned that friends help each other, and sharing makes every journey fun."),
    ]):
        scenes.append({"heading": h, "narration": t, "image_prompt": f"cute monkey and baby elephant in jungle, scene {i + 1}"})
    return {"title": "Chintu aur Gajju", "title_en": "Chintu and Gajju", "moral": "Dosti mein madad hi sabse badi taakat hai.",
            "characters": [], "scenes": scenes, "minutes": minutes}
