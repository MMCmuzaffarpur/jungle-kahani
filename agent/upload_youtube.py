"""YouTube upload (Data API v3). Secrets: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN."""
import os

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

from .config import CONFIG

SCOPES = [
    "https://www.googleapis.com/auth/youtube.upload",
    "https://www.googleapis.com/auth/youtube",
    "https://www.googleapis.com/auth/youtube.readonly",
    "https://www.googleapis.com/auth/yt-analytics.readonly",
]


def creds() -> Credentials:
    c = Credentials(
        None, refresh_token=os.environ["YT_REFRESH_TOKEN"], token_uri="https://oauth2.googleapis.com/token",
        client_id=os.environ["YT_CLIENT_ID"], client_secret=os.environ["YT_CLIENT_SECRET"], scopes=SCOPES)
    c.refresh(Request())
    return c


def upload(path: str, title: str, description: str, tags: list, thumb: str = None, short: bool = False) -> str:
    yt = build("youtube", "v3", credentials=creds(), cache_discovery=False)
    if short and "#Shorts" not in title:
        title = (title[:88] + " #Shorts")
    body = {
        "snippet": {"title": title[:100], "description": description, "tags": tags,
                    "categoryId": "1", "defaultLanguage": "hi", "defaultAudioLanguage": "hi"},
        "status": {"privacyStatus": CONFIG["youtube_privacy"],
                   "selfDeclaredMadeForKids": CONFIG["made_for_kids"],
                   "containsSyntheticMedia": True},   # AI-generated content ka sahi declaration
    }
    req = yt.videos().insert(part="snippet,status", body=body,
                             media_body=MediaFileUpload(path, chunksize=8 * 1024 * 1024, resumable=True))
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    vid = resp["id"]
    if thumb:
        try:
            yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(thumb)).execute()
        except Exception as e:
            print(f"  thumbnail set fail (channel verify hai?): {e}")
    return vid
