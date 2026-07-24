"""
Orchestrates the full pipeline for one video:
download -> transcribe -> find highlights -> cut clips -> upload
"""

import os
import subprocess
import sys


def run(cmd):
    print("\n>>>", " ".join(cmd))
    subprocess.run(cmd, check=True)


def main():
    if len(sys.argv) < 3:
        print("Usage: python pipeline.py <video_url> <video_id>")
        sys.exit(1)

    video_url = sys.argv[1]
    video_id = sys.argv[2]

    work_dir = f"work/{video_id}"
    os.makedirs(work_dir, exist_ok=True)

    source_video = f"{work_dir}/source.mp4"
    transcript_json = f"{work_dir}/transcript.json"
    highlights_json = f"{work_dir}/highlights.json"
    clips_dir = f"{work_dir}/clips"

    print("Downloading source video...")

    # Download using cookies if available
    if os.path.exists("cookies.txt"):
        run([
            "yt-dlp",
            "--cookies", "cookies.txt",
            "-f", "bestvideo[height<=1080]+bestaudio/best",
            "-o", source_video,
            video_url
        ])
    else:
        run([
            "yt-dlp",
            "-f", "bestvideo[height<=1080]+bestaudio/best",
            "-o", source_video,
            video_url
        ])

    print("Transcribing...")
    run([
        "python",
        "scripts/transcribe.py",
        source_video,
        transcript_json
    ])

    print("Finding highlights...")
    run([
        "python",
        "scripts/find_highlights.py",
        transcript_json,
        highlights_json
    ])

    print("Creating clips...")
    run([
        "python",
        "scripts/make_clips.py",
        source_video,
        highlights_json,
        clips_dir
    ])

    print("Uploading Shorts...")
    run([
        "python",
        "scripts/upload_shorts.py",
        f"{clips_dir}/manifest.json"
    ])

    os.makedirs("state", exist_ok=True)
    with open("state/last_video_id.txt", "w") as f:
        f.write(video_id)

    print("\n✅ Pipeline completed successfully!")
    print("Video ID:", video_id)


if __name__ == "__main__":
    main()
