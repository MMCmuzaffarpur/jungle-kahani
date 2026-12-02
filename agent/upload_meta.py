"""Instagram Reels + Facebook Page Reels (Meta Graph API, resumable upload - public URL nahi chahiye).
Secrets: IG_USER_ID, FB_PAGE_ID, FB_PAGE_TOKEN (long-lived Page access token)."""
import os
import time

import requests

GRAPH = "https://graph.facebook.com/v21.0"


def _bin_upload(url: str, token: str, path: str):
    size = os.path.getsize(path)
    with open(path, "rb") as f:
        r = requests.post(url, headers={"Authorization": f"OAuth {token}", "offset": "0", "file_size": str(size)},
                          data=f, timeout=900)
    r.raise_for_status()


def instagram_reel(path: str, caption: str) -> str:
    uid, token = os.environ["IG_USER_ID"], os.environ["FB_PAGE_TOKEN"]
    r = requests.post(f"{GRAPH}/{uid}/media", data={
        "media_type": "REELS", "upload_type": "resumable", "caption": caption[:2200],
        "access_token": token}, timeout=60)
    r.raise_for_status()
    j = r.json()
    cid = j["id"]
    _bin_upload(j["uri"], token, path)
    for _ in range(60):                       # processing ka intezaar
        s = requests.get(f"{GRAPH}/{cid}", params={"fields": "status_code", "access_token": token}, timeout=30).json()
        if s.get("status_code") == "FINISHED":
            break
        if s.get("status_code") == "ERROR":
            raise RuntimeError(f"IG processing error: {s}")
        time.sleep(10)
    p = requests.post(f"{GRAPH}/{uid}/media_publish", data={"creation_id": cid, "access_token": token}, timeout=60)
    p.raise_for_status()
    return p.json()["id"]


def facebook_reel(path: str, description: str) -> str:
    page, token = os.environ["FB_PAGE_ID"], os.environ["FB_PAGE_TOKEN"]
    r = requests.post(f"{GRAPH}/{page}/video_reels", data={"upload_phase": "start", "access_token": token}, timeout=60)
    r.raise_for_status()
    j = r.json()
    _bin_upload(j["upload_url"], token, path)
    f = requests.post(f"{GRAPH}/{page}/video_reels", data={
        "upload_phase": "finish", "video_id": j["video_id"], "video_state": "PUBLISHED",
        "description": description[:2200], "access_token": token}, timeout=120)
    f.raise_for_status()
    return j["video_id"]
