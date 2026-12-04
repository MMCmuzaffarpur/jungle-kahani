"""Ek tasveer se chalta hua clip banana. Kai tareeke (providers), ek fail ho to agla try hota hai:
  fal       - paid (FAL_KEY), sabse behtar aur bharosemand        https://fal.ai
  hf        - free Hugging Face Space (HF_TOKEN se zyada quota)    kabhi-kabhi busy/band
  kenburns  - sirf tasveer par zoom (AI nahi), hamesha chalta hai
"""
import base64
import os
import shutil
import subprocess
from pathlib import Path

import requests

from .config import CONFIG
from .util import ffmpeg

SHORT = CONFIG["short"]


def fal_clip(image: str, motion: str, out: str, seed: int) -> str:
    if not os.environ.get("FAL_KEY"):
        raise RuntimeError("FAL_KEY set nahi hai")
    import fal_client

    try:
        image_url = fal_client.upload_file(image)
    except Exception:  # upload na chale to data-URI bhej do
        b = base64.b64encode(Path(image).read_bytes()).decode()
        image_url = f"data:image/png;base64,{b}"
    res = fal_client.subscribe(SHORT["fal_model"], arguments={
        "image_url": image_url,
        "prompt": motion + ", 3D Pixar style animation, smooth natural motion, consistent character, high quality",
        "num_frames": SHORT["fal_frames"],
        "frames_per_second": SHORT["fal_fps"],
        "resolution": "720p",
        "aspect_ratio": "9:16",
        "seed": seed,
    })
    url = res["video"]["url"]
    r = requests.get(url, timeout=300)
    r.raise_for_status()
    Path(out).write_bytes(r.content)
    return out


def hf_clip(image: str, motion: str, out: str, seed: int) -> str:
    from gradio_client import Client, handle_file

    token = os.environ.get("HF_TOKEN") or None
    try:
        client = Client(SHORT["hf_space"], hf_token=token)
    except TypeError:
        client = Client(SHORT["hf_space"], token=token)
    res = client.predict(
        handle_file(image), motion + ", 3D Pixar style animation, smooth natural motion",
        1024, 576,                     # height, width (9:16)
        "static, blurry, low quality, deformed, text, watermark",
        float(SHORT["clip_seconds"]), 0.0, 4, seed, False,
        api_name="/generate_video")
    path = res[0] if isinstance(res, (list, tuple)) else res
    if isinstance(path, dict):
        path = path.get("video") or path.get("path")
    if not path or not Path(path).exists():
        raise RuntimeError(f"HF Space se video nahi mili: {res!r}"[:200])
    shutil.copy(path, out)
    return out


def kenburns_clip(image: str, motion: str, out: str, seed: int) -> str:
    """Tasveer par dheere zoom/pan (AI clip nahi)."""
    fps, secs = 30, SHORT["clip_seconds"]
    frames = int(fps * secs)
    zoom_in = seed % 2 == 0
    z = "min(zoom+0.0012,1.25)" if zoom_in else "if(eq(on,1),1.25,max(zoom-0.0012,1.0))"
    vf = (f"scale=2160:3840:force_original_aspect_ratio=increase,crop=2160:3840,"
          f"zoompan=z='{z}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={frames}:s=1080x1920:fps={fps},format=yuv420p")
    ffmpeg(["-i", image, "-vf", vf, "-t", str(secs), "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p"], out)
    return out


PROVIDERS = {"fal": fal_clip, "hf": hf_clip, "kenburns": kenburns_clip}


def make_clip(image: str, motion: str, out: str, seed: int, order=None):
    """(clip_path, provider_used) deta hai. Pehla jo chale wahi."""
    if order is None:
        order = [os.environ["VIDEO_PROVIDER"]] if os.environ.get("VIDEO_PROVIDER") else list(SHORT["providers"])
    if not SHORT["allow_kenburns_fallback"]:
        order = [p for p in order if p != "kenburns"]
    last = None
    for name in order:
        try:
            print(f"      clip provider: {name}")
            return PROVIDERS[name](image, motion, out, seed), name
        except Exception as e:
            last = e
            print(f"      {name} fail: {str(e)[:220]}")
    raise RuntimeError(f"Koi bhi provider clip nahi bana saka. Aakhri error: {last}")
