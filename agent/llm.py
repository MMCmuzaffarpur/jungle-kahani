
"""Gemini API wrapper with JSON validation and automatic repair."""

import json
import os
import re
import time
from pathlib import Path

import requests

MODELS = [
    "gemini-3.5-flash-lite",
    "gemini-3.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-2.5-flash",
]

LOG_FILE = Path("logs/gemini_json_errors.log")


def save_error(message, raw=""):
    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    with LOG_FILE.open("a", encoding="utf-8") as f:
        f.write("\n\n" + "=" * 60 + "\n")
        f.write(message + "\n")
        f.write(raw[:20000])


def ask(prompt: str, json_mode=False,
        temperature=0.7, retries=3) -> str:

    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("GEMINI_API_KEY set nahi hai")

    models = (
        [os.environ["GEMINI_MODEL"]]
        if os.environ.get("GEMINI_MODEL")
        else MODELS
    )

    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": temperature,
            "maxOutputTokens": 8192,
        },
    }

    if json_mode:
        body["generationConfig"]["responseMimeType"] = "application/json"

    last = None

    for model in models:
        url = (
            "https://generativelanguage.googleapis.com/"
            f"v1beta/models/{model}:generateContent"
        )

        for attempt in range(retries):
            try:
                response = requests.post(
                    url,
                    params={"key": key},
                    json=body,
                    timeout=180,
                )

                if response.status_code == 200:
                    data = response.json()
                    candidates = data.get("candidates", [])

                    if not candidates:
                        last = "Gemini returned no candidates"
                        save_error(last, response.text)
                        break

                    candidate = candidates[0]
                    finish = candidate.get("finishReason", "")

                    if finish == "MAX_TOKENS":
                        last = f"{model}: Response truncated (MAX_TOKENS)"
                        save_error(last, response.text)
                        break

                    parts = candidate.get("content", {}).get("parts", [])
                    result = "".join(
                        p.get("text", "")
                        for p in parts
                        if isinstance(p, dict)
                    )

                    if result.strip():
                        return result

                    last = f"{model}: Empty response"
                    save_error(last, response.text)
                    break

                if response.status_code in (429, 500, 503):
                    last = f"{model}: HTTP {response.status_code}"
                    time.sleep(5 * (attempt + 1))
                    continue

                if response.status_code in (400, 403, 404):
                    last = f"{model}: {response.status_code} {response.text[:500]}"
                    save_error(last)
                    break

                raise RuntimeError(
                    f"Gemini error {response.status_code}: "
                    f"{response.text[:500]}"
                )

            except requests.RequestException as e:
                last = str(e)
                time.sleep(5 * (attempt + 1))

    raise RuntimeError(f"Gemini fail: {last}")


def clean_json(text):
    text = text.strip()

    # Remove Markdown code fences if present.
    text = re.sub(
        r"^\s*```(?:json)?\s*",
        "",
        text,
        flags=re.IGNORECASE,
    )
    text = re.sub(r"\s*```\s*$", "", text)

    # Extract the first complete JSON object or array.
    decoder = json.JSONDecoder()

    for i, char in enumerate(text):
        if char in "{[":
            try:
                result, end = decoder.raw_decode(text[i:])
                return result
            except json.JSONDecodeError:
                continue

    raise ValueError("No valid JSON object or array found")


def ask_json(prompt: str, **kw):

    last_error = None
    raw = ""

    for attempt in range(3):

        current_prompt = prompt

        if attempt > 0:
            current_prompt += f"""

IMPORTANT: Your previous JSON response was invalid.

Parsing error: {last_error}

Previous response:
{raw[:5000]}

Generate the COMPLETE corrected JSON again.
Do not add Markdown fences or explanations.
Do not truncate the response.
"""

        raw = ask(
            current_prompt,
            json_mode=True,
            **kw
        )

        try:
<<<<<<< Updated upstream
            return clean_json(raw)

        except (ValueError, json.JSONDecodeError) as e:
            last_error = str(e)

            save_error(
                f"JSON attempt {attempt + 1} failed: {last_error}",
                raw,
            )

            print(
                f"  JSON error attempt {attempt + 1}/3: "
                f"{last_error}"
            )

    raise RuntimeError(
        f"JSON parse failed after 3 attempts: {last_error}. "
        f"Check {LOG_FILE}"
    )
=======
            return json.loads(text)
        except json.JSONDecodeError as e:
            err = e
    raise RuntimeError(f"JSON parse fail: {err}")
>>>>>>> Stashed changes
