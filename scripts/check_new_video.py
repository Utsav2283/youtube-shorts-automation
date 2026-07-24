"""
Checks the source channel's RSS feed for a new video.
Writes results to GITHUB_OUTPUT so the workflow can decide next steps.
No API key needed - RSS feed is public and free.
"""
import os
import feedparser

CHANNEL_ID = os.environ["SOURCE_CHANNEL_ID"]
STATE_FILE = "state/last_video_id.txt"


def get_latest_video():
    url = f"https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL_ID}"
    feed = feedparser.parse(url)
    if not feed.entries:
        return None
    entry = feed.entries[0]
    return {
        "video_id": entry.yt_videoid,
        "video_url": entry.link,
        "title": entry.title,
    }


def main():
    latest = get_latest_video()
    gh_output = os.environ.get("GITHUB_OUTPUT")

    if latest is None:
        print("Could not fetch feed or channel has no videos.")
        if gh_output:
            with open(gh_output, "a") as f:
                f.write("new_video=false\n")
        return

    last_id = ""
    if os.path.exists(STATE_FILE):
        last_id = open(STATE_FILE).read().strip()

    if latest["video_id"] != last_id:
        print(f"New video found: {latest['title']} ({latest['video_id']})")
        if gh_output:
            with open(gh_output, "a") as f:
                f.write("new_video=true\n")
                f.write(f"video_id={latest['video_id']}\n")
                f.write(f"video_url={latest['video_url']}\n")
    else:
        print("No new video since last check.")
        if gh_output:
            with open(gh_output, "a") as f:
                f.write("new_video=false\n")


if __name__ == "__main__":
    main()
