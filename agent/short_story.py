"""Roz ki 10-20 sec ki 3D Short: kahani, 3 shots (image + motion prompt + Hindi narration) aur YouTube SEO, ek hi Gemini call se."""
from .config import CONFIG
from .llm import ask_json


def _find_shots(res):
    if isinstance(res, list):
        if res and all(isinstance(x, dict) for x in res) and any("image_prompt" in x or "narration" in x for x in res):
            return res
        for x in res:
            r = _find_shots(x)
            if r:
                return r
        return []
    if isinstance(res, dict):
        for k in ("shots", "Shots", "scenes"):
            if isinstance(res.get(k), list) and res[k]:
                return res[k]
        for v in res.values():
            if isinstance(v, (dict, list)):
                r = _find_shots(v)
                if r:
                    return r
    return []


def _find_meta(res):
    if isinstance(res, dict):
        if _find_shots(res) and ("title" in res or "shots" in res):
            return res
        for v in res.values():
            if isinstance(v, (dict, list)):
                r = _find_meta(v)
                if r:
                    return r
    if isinstance(res, list):
        for x in res:
            r = _find_meta(x)
            if r:
                return r
    return None


def generate_short(history: list, learnings: str = "") -> dict:
    cfg = CONFIG["short"]
    n = cfg["shots"]
    past = "; ".join(h["title"] for h in history[-40:]) or "koi nahi"
    prompt = f"""
Tum bachchon (age 3-8) ke liye viral 3D cartoon YouTube Shorts ke writer + YouTube SEO expert ho. Channel: {CONFIG['channel_name']}.
Ek bilkul NAYI 15 second ki mazedaar jungle mini-kahani likho (ek hi chhota moment, ant mein hansi ya pyari seekh).
Pehle ki shorts (repeat mat karo): {past}
Channel se seekhi baatein: {learnings or 'abhi koi nahi'}

Kirdaar (inme se 1-2 chuno, har shot mein WAHI looks likho): {cfg['characters']}

Exactly {n} shots. Har shot ek 5 second ka clip hoga. Rules:
- "image_prompt": English, 2-3 sentences. Kirdaar ka poora look dobara likho, setting, action, emotion, camera angle. 3D Pixar-style, vertical 9:16. Koi text/letters nahi.
- "motion_prompt": English, 1-2 sentences: kya hilega/karega (jaise "the monkey jumps and laughs, camera slowly pushes in").
- "narration": Hindi (Devanagari), bahut chhoti, 8-12 shabd, bachchon ko bolne layak. Sab shots milake 25-35 shabd se zyada nahi.
- Pehle shot mein hook ho (turant dilchasp), aakhri shot mein pyari seekh ya hansi.
Metadata: "title" Hindi/Hinglish max 55 characters + 1 emoji, "title_en" English, "description" Hindi 2-3 line (keywords naturally),
"tags" 12 tags (Hindi+English), "hashtags" 3 hashtags.
SIRF ek JSON object do (list nahi):
{{"title":"","title_en":"","description":"","tags":[""],"hashtags":["#HindiKahani","#Shorts","#KidsStories"],
"shots":[{{"image_prompt":"","motion_prompt":"","narration":""}}]}}"""
    meta, raw = None, None
    for attempt in range(4):
        raw = ask_json(prompt)
        meta = _find_meta(raw)
        if meta:
            break
        print(f"  short mein shots nahi mile (try {attempt + 1}/4)")
    if not meta:
        raise RuntimeError(f"Short ka script nahi bana. Aakhri jawab: {str(raw)[:300]}")
    shots = []
    for k, s in enumerate(_find_shots(meta)[:n]):
        if not isinstance(s, dict):
            s = {"narration": str(s)}
        s.setdefault("image_prompt", "cute 3D cartoon jungle animals, Pixar style")
        s.setdefault("motion_prompt", "the character moves happily, gentle camera push in")
        s.setdefault("narration", "")
        shots.append(s)
    if len(shots) < 2:
        raise RuntimeError(f"Sirf {len(shots)} shots mile")
    tags = [str(t).replace("<", "").replace(">", "") for t in (meta.get("tags") or [])]
    for t in cfg["tags_extra"]:
        if t not in tags:
            tags.append(t)
    total, kept = 0, []
    for t in tags:
        if total + len(t) + 1 > 450:
            break
        kept.append(t)
        total += len(t) + 1
    hashtags = [str(h) for h in (meta.get("hashtags") or [])][:3] or ["#HindiKahani", "#Shorts", "#KidsStories"]
    if "#Shorts" not in hashtags:
        hashtags = hashtags[:2] + ["#Shorts"]
    title = str(meta.get("title") or "Jungle Kahani")[:80]
    desc = (f"{meta.get('description') or title}\n\n"
            f"🔔 {CONFIG['channel_name']} ko subscribe karo - roz nayi 3D jungle kahani!\n\n" + " ".join(hashtags))
    return {"title": title, "title_en": str(meta.get("title_en") or title), "description": desc[:4900],
            "tags": kept, "hashtags": hashtags, "shots": shots}


def demo_short() -> dict:
    return {"title": "Chintu ka Kela", "title_en": "Chintu's Banana", "description": "test #Shorts", "tags": ["test"],
            "hashtags": ["#Shorts"], "shots": [
                {"image_prompt": "cute monkey in jungle holding banana", "motion_prompt": "monkey jumps", "narration": "Chintu ko mila ek bada kela."},
                {"image_prompt": "baby elephant looks hungry", "motion_prompt": "elephant sways", "narration": "Gajju bhookha tha."},
                {"image_prompt": "monkey shares banana with elephant", "motion_prompt": "they smile", "narration": "Chintu ne kela baant diya!"}]}
