"""
Orchestrates the full pipeline for one video:
download -> transcribe -> find highlights -> cut clips -> upload
"""
import os
import subprocess
import sys

def run(cmd):
    print(f"\n>>> {' '.join(cmd)}")
    subprocess.run(cmd, check=True)


def main():
    video_url = sys.argv[1]
    video_id = sys.argv[2]

    work_dir = f"work/{video_id}"
    os.makedirs(work_dir, exist_ok=True)

    source_video = f"{work_dir}/source.mp4"
    transcript_json = f"{work_dir}/transcript.json"
    highlights_json = f"{work_dir}/highlights.json"
    clips_dir = f"{work_dir}/clips"

    # 1. Download source video
    run(["yt-dlp", "-f", "bestvideo[height<=1080]+bestaudio/best", "-o", source_video, video_url])

    # 2. Transcribe
    run(["python", "scripts/transcribe.py", source_video, transcript_json])

    # 3. Find highlight moments + generate metadata
    run(["python", "scripts/find_highlights.py", transcript_json, highlights_json])

    # 4. Cut and crop clips
    run(["python", "scripts/make_clips.py", source_video, highlights_json, clips_dir])

    # 5. Upload to YouTube
    run(["python", "scripts/upload_shorts.py", f"{clips_dir}/manifest.json"])

    # 6. Update state so we don't reprocess this video
    os.makedirs("state", exist_ok=True)
    with open("state/last_video_id.txt", "w") as f:
        f.write(video_id)

    print("\nPipeline complete for video:", video_id)


if __name__ == "__main__":
    main()
