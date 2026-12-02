"""Gemini free API wrapper (GEMINI_API_KEY chahiye: https://aistudio.google.com/apikey)."""
import json
import os
import re
import time

import requests

# Ek model band ho jaye to agla try hota hai. GEMINI_MODEL secret/env se zabardasti ek model chun sakte ho.
MODELS = ["gemini-3.5-flash-lite", "gemini-3.5-flash", "gemini-2.5-flash-lite", "gemini-2.5-flash"]


def ask(prompt: str, json_mode: bool = False, temperature: float = 0.9, retries: int = 5) -> str:
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("GEMINI_API_KEY set nahi hai")
    models = [os.environ["GEMINI_MODEL"]] if os.environ.get("GEMINI_MODEL") else MODELS
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": temperature},
    }
    if json_mode:
        body["generationConfig"]["responseMimeType"] = "application/json"
    last = None
    for model in models:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        for i in range(retries):
            r = requests.post(url, params={"key": key}, json=body, timeout=180)
            if r.status_code == 200:
                try:
                    return r.json()["candidates"][0]["content"]["parts"][0]["text"]
                except (KeyError, IndexError):
                    last = r.text[:300]
            elif r.status_code in (429, 500, 503):
                last = f"{model}: {r.status_code}"
            elif r.status_code in (400, 403, 404):
                last = f"{model}: {r.status_code} {r.text[:200]}"
                print(f"  model {model} nahi chala ({r.status_code}), agla try karta hoon")
                break
            else:
                raise RuntimeError(f"Gemini error {r.status_code}: {r.text[:300]}")
            time.sleep(10 * (i + 1))
    raise RuntimeError(f"Gemini fail: {last}")


def ask_json(prompt: str, **kw):
    err = None
    for _ in range(3):
        text = ask(prompt, json_mode=True, **kw)
        text = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.M).strip()
        try:
            return json.loads(text)
        except json.JSONDecodeError as e:
            err = e
    raise RuntimeError(f"JSON parse fail: {err}")
