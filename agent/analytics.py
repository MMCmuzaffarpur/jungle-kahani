"""Hafte mein ek baar: YouTube stats padho, LLM se samjho "view/subscriber kyu nahi aa rahe",
reports/diagnosis.md likho aur state/learnings.txt update karo (roz ki story isi se seekhti hai)."""
import datetime as dt
import json
from pathlib import Path

from googleapiclient.discovery import build

from .llm import ask
from .upload_youtube import creds

ROOT = Path(__file__).resolve().parent.parent


def collect(days: int = 28) -> list:
    c = creds()
    ya = build("youtubeAnalytics", "v2", credentials=c, cache_discovery=False)
    yt = build("youtube", "v3", credentials=c, cache_discovery=False)
    end = dt.date.today() - dt.timedelta(days=1)
    start = end - dt.timedelta(days=days)
    rep = ya.reports().query(
        ids="channel==MINE", startDate=str(start), endDate=str(end), dimensions="video", sort="-views", maxResults=30,
        metrics="views,estimatedMinutesWatched,averageViewDuration,averageViewPercentage,subscribersGained,likes,comments,shares",
    ).execute()
    rows = rep.get("rows", [])
    ids = [r[0] for r in rows]
    titles = {}
    for i in range(0, len(ids), 50):
        for it in yt.videos().list(part="snippet,contentDetails", id=",".join(ids[i:i + 50])).execute()["items"]:
            titles[it["id"]] = it["snippet"]["title"]
    return [{"title": titles.get(r[0], r[0]), "views": r[1], "watch_min": r[2], "avg_view_sec": r[3],
             "avg_view_pct": round(r[4], 1), "subs": r[5], "likes": r[6], "comments": r[7], "shares": r[8]} for r in rows]


def run():
    data = collect()
    if not data:
        print("Abhi analytics data nahi (channel naya hai?)")
        return
    out = ask(f"""
Tum YouTube growth coach ho. Ye ek bachchon ke Hindi jungle-kahani channel ke pichhle 28 din ke video stats hain:
{json.dumps(data, ensure_ascii=False)}
Hindi/Hinglish mein batao:
1) Views kyu kam hain? (title/thumbnail/retention/length/Shorts-vs-long ke hisaab se, data se saboot do)
2) Subscribers kyu nahi badh rahe?
3) Top 5 concrete badlaav jo agle 7 din mein karne hain.
4) Last mein "LEARNINGS:" se shuru ek 3-4 line ka paragraph jo story-writer AI ko diya jayega (kaun si theme/title style/length chal rahi hai).""",
        temperature=0.4)
    (ROOT / "reports").mkdir(exist_ok=True)
    (ROOT / "reports" / "diagnosis.md").write_text(out, encoding="utf-8")
    if "LEARNINGS:" in out:
        (ROOT / "state").mkdir(exist_ok=True)
        (ROOT / "state" / "learnings.txt").write_text(out.split("LEARNINGS:")[-1].strip(), encoding="utf-8")
    print("reports/diagnosis.md update ho gaya")


if __name__ == "__main__":
    run()
