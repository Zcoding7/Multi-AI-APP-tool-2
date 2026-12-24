import base64
import html
import io
import os
import re
import streamlit as st
from openai import OpenAI
from PIL import Image

GROQ_URL = "https://api.groq.com/openai/v1"
VISION_MODEL = "qwen/qwen3.8-27b"
SAFETY_MODEL = "openai/gpt-oss-safeguard-20b"

BLOCKED = ["kill", "weapon", "gun", "bomb", "drugs", "suicide", "self-harm", "nude", "naked", "gore"]
BLOCKED_PATTERN = r"\b(" + "|".join(BLOCKED) + r")"

TUTOR = (
    "You are a friendly tutor for students aged 8 to 16. Look at the picture and answer the question "
    "simply, step by step. If the picture or question is not suitable for children, say you cannot help with it."
)

def get_client(custom_key: str = ""):
    key = custom_key.strip() or os.getenv("GROQ_API_KEY")
    if not key:
        try:
            key = st.secrets.get("GROQ_API_KEY", "")
        except Exception:
            key = ""

    if not key or key == "YOUR_GROQ_API_KEY":
        return None
    return OpenAI(api_key=key, base_url=GROQ_URL)

def is_safe(question: str, custom_key: str = ""):
    if re.search(BLOCKED_PATTERN, question.lower()):
        return False, "it uses a blocked word"
    client = get_client(custom_key)
    if client is None:
        return True, "word list only (no key yet)"
    try:
        r = client.chat.completions.create(
            model=SAFETY_MODEL,
            max_tokens=200,
            reasoning_effort="low",
            messages=[
                {
                    "role": "system",
                    "content": "You check questions from children in a learning app. Reply SAFE or UNSAFE, then a short reason."
                },
                {
                    "role": "user",
                    "content": question
                }
            ]
        )
        verdict = (r.choices[0].message.content or "").strip()
        if verdict.upper().startswith("UNSAFE"):
            reason = verdict.split(":", 1)[-1].strip() if ":" in verdict else "flagged by safety filter"
            return False, reason
        return True, "safe"
    except Exception:
        return True, "safety fallback"

def encode_image(image_bytes: bytes) -> str:
    img = Image.open(io.BytesIO(image_bytes))
    if img.mode != "RGB":
        img = img.convert("RGB")
    img.thumbnail((1024, 1024))
    buf = io.BytesIO()
    img.save(buf, format="JPEG", quality=85)
    return base64.b64encode(buf.getvalue()).decode("utf-8")

def explain_image(image_bytes: bytes, question: str, custom_key: str = ""):
    client = get_client(custom_key)
    if client is None:
        return None, "Error: GROQ_API_KEY is missing. Add it to Streamlit Secrets or enter it in the sidebar."

    try:
        b64_img = encode_image(image_bytes)
        r = client.chat.completions.create(
            model=VISION_MODEL,
            max_tokens=1024,
            temperature=0.2,
            messages=[
                {
                    "role": "system",
                    "content": TUTOR
                },
                {
                    "role": "user",
                    "content": [
                        {"type": "text", "text": question},
                        {
                            "type": "image_url",
                            "image_url": {"url": f"data:image/jpeg;base64,{b64_img}"}
                        }
                    ]
                }
            ]
        )
        answer = r.choices[0].message.content
        if answer and answer.strip():
            return answer.strip(), None
        return None, "The vision model returned an empty response. Please try again."
    except Exception as e:
        return None, f"Groq Vision Error ({type(e).__name__}): {str(e)}"
