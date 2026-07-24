"""
Transcribes the downloaded video using faster-whisper (runs on CPU, free).
Outputs a JSON list of segments with start/end timestamps and text.
"""
import json
import sys
from faster_whisper import WhisperModel

def transcribe(video_path, output_json_path, model_size="small"):
    # "small" is a good balance of speed/accuracy on GitHub Actions' free CPU runners.
    # Use "base" if videos are long and you're hitting time limits.
    model = WhisperModel(model_size, device="cpu", compute_type="int8")

    segments, info = model.transcribe(video_path, beam_size=5, vad_filter=True)

    result = []
    for seg in segments:
        result.append({
            "start": round(seg.start, 2),
            "end": round(seg.end, 2),
            "text": seg.text.strip(),
        })

    with open(output_json_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)

    print(f"Transcribed {len(result)} segments -> {output_json_path}")


if __name__ == "__main__":
    video_path = sys.argv[1]
    output_json_path = sys.argv[2]
    transcribe(video_path, output_json_path)
