"""
Cuts clips from the source video at the given timestamps and
reframes them to 9:16 vertical (1080x1920) for YouTube Shorts.
"""
import json
import os
import subprocess
import sys

def cut_and_crop(source_video, start, end, output_path):
    duration = end - start
    # crop to 9:16 centered, then scale to 1080x1920
    vf = "crop=ih*9/16:ih,scale=1080:1920"
    cmd = [
        "ffmpeg", "-y",
        "-ss", str(start),
        "-i", source_video,
        "-t", str(duration),
        "-vf", vf,
        "-c:v", "libx264", "-preset", "fast", "-crf", "20",
        "-c:a", "aac", "-b:a", "128k",
        output_path,
    ]
    subprocess.run(cmd, check=True)


def main():
    source_video = sys.argv[1]
    highlights_json = sys.argv[2]
    output_dir = sys.argv[3]

    os.makedirs(output_dir, exist_ok=True)

    with open(highlights_json, "r", encoding="utf-8") as f:
        data = json.load(f)

    clips = data.get("clips", [])
    manifest = []

    for i, clip in enumerate(clips):
        out_path = os.path.join(output_dir, f"clip_{i}.mp4")
        cut_and_crop(source_video, clip["start"], clip["end"], out_path)
        manifest.append({
            "file": out_path,
            "title": clip["title"],
            "description": clip["description"],
            "tags": clip["tags"],
        })
        print(f"Created {out_path}")

    with open(os.path.join(output_dir, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
