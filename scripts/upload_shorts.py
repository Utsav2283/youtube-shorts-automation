"""
Uploads each clip in the manifest to YOUR YouTube channel using the
YouTube Data API v3, tagging them as Shorts (#Shorts in title, vertical format).

Needs a refresh token generated once locally via get_youtube_token.py.
"""
import json
import os
import sys

from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload

def get_youtube_client():
    creds = Credentials(
        token=None,
        refresh_token=os.environ["YT_REFRESH_TOKEN"],
        token_uri="https://oauth2.googleapis.com/token",
        client_id=os.environ["YT_CLIENT_ID"],
        client_secret=os.environ["YT_CLIENT_SECRET"],
        scopes=["https://www.googleapis.com/auth/youtube.upload"],
    )
    return build("youtube", "v3", credentials=creds)


def upload_clip(youtube, clip):
    title = clip["title"]
    if "#shorts" not in title.lower():
        title = f"{title} #Shorts"

    body = {
        "snippet": {
            "title": title[:100],
            "description": clip["description"],
            "tags": clip["tags"],
            "categoryId": "24",  # Entertainment - change if needed
        },
        "status": {
            "privacyStatus": "public",  # change to "private" to review before publishing
            "selfDeclaredMadeForKids": False,
        },
    }

    media = MediaFileUpload(clip["file"], chunksize=-1, resumable=True, mimetype="video/mp4")
    request = youtube.videos().insert(part="snippet,status", body=body, media_body=media)

    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"Uploading {clip['file']}: {int(status.progress() * 100)}%")

    print(f"Uploaded: https://youtube.com/shorts/{response['id']}")
    return response["id"]


def main():
    manifest_path = sys.argv[1]

    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    youtube = get_youtube_client()

    for clip in manifest:
        upload_clip(youtube, clip)


if __name__ == "__main__":
    main()
