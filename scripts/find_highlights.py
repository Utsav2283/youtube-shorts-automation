"""
Sends the transcript to Groq's free LLM API and asks it to:
1. Pick the best 3-5 short-form-worthy moments (with timestamps)
2. Generate a title, description, and tags for each clip

Get a free Groq API key at https://console.groq.com (no credit card needed).
"""
import json
import os
import sys
import requests

GROQ_API_KEY = os.environ["GROQ_API_KEY"]
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"
MODEL = "llama-3.3-70b-versatile"  # free tier model on Groq

MAX_CLIPS = int(os.environ.get("MAX_CLIPS_PER_VIDEO", "3"))
MIN_CLIP_LEN = 15   # seconds
MAX_CLIP_LEN = 59   # keep under 60s for Shorts


def build_prompt(transcript_segments):
    transcript_text = "\n".join(
        f"[{s['start']}s - {s['end']}s] {s['text']}" for s in transcript_segments
    )

    return f"""You are an expert short-form video editor. Below is a timestamped transcript
of a YouTube video. Identify the {MAX_CLIPS} BEST self-contained moments that would work
as standalone YouTube Shorts (funny, shocking, emotional, high-value, or a strong hook + punchline).

Rules:
- Each clip must be between {MIN_CLIP_LEN} and {MAX_CLIP_LEN} seconds long.
- Use the exact start/end times from the transcript (snap to segment boundaries).
- Each clip should make sense on its own without needing the rest of the video.
- Also write a catchy title (under 90 characters, include relevant emojis sparingly),
  a short description (2-3 sentences, include a call-to-action), and 8-12 relevant tags.

Respond ONLY with valid JSON, no markdown, no preamble, in this exact format:
{{
  "clips": [
    {{
      "start": 12.5,
      "end": 45.0,
      "title": "...",
      "description": "...",
      "tags": ["tag1", "tag2", "..."]
    }}
  ]
}}

TRANSCRIPT:
{transcript_text}
"""


def main():
    transcript_path = sys.argv[1]
    output_path = sys.argv[2]

    with open(transcript_path, "r", encoding="utf-8") as f:
        segments = json.load(f)

    prompt = build_prompt(segments)

    resp = requests.post(
        GROQ_URL,
        headers={
            "Authorization": f"Bearer {GROQ_API_KEY}",
            "Content-Type": "application/json",
        },
        json={
            "model": MODEL,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.7,
            "response_format": {"type": "json_object"},
        },
        timeout=120,
    )
    resp.raise_for_status()
    content = resp.json()["choices"][0]["message"]["content"]
    clips_data = json.loads(content)

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(clips_data, f, ensure_ascii=False, indent=2)

    print(f"Found {len(clips_data.get('clips', []))} highlight clips -> {output_path}")


if __name__ == "__main__":
    main()
