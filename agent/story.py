"""Roz nayi jungle kahani: pehle outline, phir scene-by-scene Hindi narration + image prompts."""
from .config import CONFIG
from .llm import ask_json


def _find_scenes(res):
    """Gemini kabhi dict, kabhi list, kabhi {"story": {...}} deta hai. Jahan bhi scenes ki list ho, wo nikaalo."""
    if isinstance(res, list):
        if res and all(isinstance(x, dict) for x in res) and any(("heading" in x or "beat" in x or "narration" in x) for x in res):
            return res
        for x in res:
            r = _find_scenes(x)
            if r:
                return r
        return []
    if isinstance(res, dict):
        for k in ("scenes", "Scenes", "scene_list", "story_scenes"):
            if isinstance(res.get(k), list) and res[k]:
                return res[k]
        for v in res.values():
            if isinstance(v, (dict, list)):
                r = _find_scenes(v)
                if r:
                    return r
    return []


def _find_outline(res):
    """Wo dict jisme title/moral/scenes ho."""
    if isinstance(res, dict):
        if _find_scenes(res) and ("title" in res or "scenes" in res):
            return res
        for v in res.values():
            if isinstance(v, (dict, list)):
                r = _find_outline(v)
                if r:
                    return r
    if isinstance(res, list):
        for x in res:
            r = _find_outline(x)
            if r:
                return r
    return None


def generate_story(minutes: int, history: list, learnings: str = "") -> dict:
    n = max(4, round(minutes * 60 / CONFIG["seconds_per_scene"]))
    past = "; ".join(h["title"] for h in history[-40:]) or "koi nahi"
    prompt = f"""
Tum bachchon (age 3-8) ki jungle kahaniyon ke best writer ho. {CONFIG['language']} mein ek bilkul NAYI kahani ka outline banao.
Pehle ki kahaniyan (inhe repeat mat karo): {past}
Channel se seekhi baatein (agar hon): {learnings or 'abhi koi nahi'}

Rules: jaanwar kirdaar, ek saaf seekh (moral: dosti, imaandari, mehnat, sharing, bahaduri...), hasi + thoda romanch, darawna kuch nahi.
Exactly {n} scenes hon. SIRF ek JSON object do (list nahi), is shape mein:
{{
 "title": "kahani ka chhota Hindi title",
 "title_en": "English title",
 "moral": "ek line ki seekh (Hindi)",
 "characters": [{{"name":"...", "look":"English mein visual description: animal, colors, clothes, size"}}],
 "scenes": [{{"heading":"2-4 shabd ka Hindi heading", "beat":"is scene mein kya hota hai (1-2 line, Hindi)"}}]
}}"""
    outline, raw = None, None
    for attempt in range(4):
        raw = ask_json(prompt)
        outline = _find_outline(raw)
        if not outline and _find_scenes(raw):      # sirf scenes ki list aayi, title waghera nahi
            outline = {"scenes": _find_scenes(raw)}
        if outline:
            break
        keys = list(raw.keys()) if isinstance(raw, dict) else type(raw).__name__
        print(f"  outline mein scenes nahi mile (try {attempt + 1}/4), Gemini ne diya: {keys}")
    if not outline:
        raise RuntimeError(f"Gemini se kahani ka outline nahi bana. Aakhri jawab: {str(raw)[:400]}")

    outline = dict(outline)
    outline.setdefault("title", "Jungle Kahani")
    outline.setdefault("title_en", "Jungle Story")
    outline.setdefault("moral", "Dosti sabse badi taakat hai.")
    chars = "; ".join(
        f"{c.get('name', '')} = {c.get('look', '')}"
        for c in (outline.get("characters") or []) if isinstance(c, dict)
    )
    scenes = []
    for k, s in enumerate(_find_scenes(outline)[:n]):
        if not isinstance(s, dict):
            s = {"heading": f"Scene {k + 1}", "beat": str(s)}
        s.setdefault("heading", f"Scene {k + 1}")
        s.setdefault("beat", "")
        scenes.append(s)
    if len(scenes) < 3:
        raise RuntimeError(f"Sirf {len(scenes)} scenes mile, kam se kam 3 chahiye")

    out, prev_tail = [], ""
    batch = 5
    for i in range(0, len(scenes), batch):
        part = scenes[i:i + batch]
        last_note = ""
        if i + batch >= len(scenes):
            last_note = "Aakhri scene mein seekh bhi bolo: " + outline["moral"]
        step_prompt = f"""
Kahani: {outline['title']}. Kirdaar looks: {chars}
Pichla hissa khatam hua yahan: "{prev_tail}"
Ab ye scenes likho (scene number {i + 1} se). Har scene ka narration {CONFIG['language']} (Devanagari) mein, simple bol-chaal ki bhasha,
LAGBHAG 105-120 shabd (ek scene ~45 sec bolne layak), sunne mein maza aaye, chhote vaakya, kuch sawaal bachchon se.
{last_note}
Har scene ke liye "image_prompt" English mein do: wohi kirdaar looks yaad rakh kar, setting + action + emotion, 1-2 sentence.
Scenes: {part}
SIRF is shape ka JSON object do: {{"scenes":[{{"narration":"...", "image_prompt":"..."}}]}}"""
        items = []
        for attempt in range(3):
            items = [x for x in _find_scenes(ask_json(step_prompt)) if isinstance(x, (dict, str))]
            if len(items) >= len(part):
                break
            print(f"  batch {i // batch + 1}: {len(items)}/{len(part)} scenes mile, dobara try ({attempt + 1}/3)")
        for s, meta in zip(items, part):
            if not isinstance(s, dict):
                s = {"narration": str(s)}
            s.setdefault("narration", meta.get("beat", ""))
            s.setdefault("image_prompt", meta.get("beat", "") or "cute jungle animals")
            s["heading"] = meta["heading"]
            out.append(s)
        if out:
            prev_tail = out[-1]["narration"][-200:]
    if len(out) < 3:
        raise RuntimeError(f"Narration sirf {len(out)} scenes ki bani, kam se kam 3 chahiye")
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
