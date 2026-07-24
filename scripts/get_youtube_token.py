"""
RUN THIS ONLY ONCE, ON YOUR OWN LAPTOP (not on GitHub Actions).
It opens a browser, asks you to log in with the YouTube account where
clips should be uploaded, and prints a refresh token you paste into
GitHub Secrets. After this, GitHub Actions can upload without a browser.

Setup before running:
1. Go to https://console.cloud.google.com/
2. Create a project -> Enable "YouTube Data API v3"
3. Create OAuth Client ID credentials (type: Desktop app)
4. Download the client_secret.json and put it next to this script
"""
from google_auth_oauthlib.flow import InstalledAppFlow

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]

def main():
    flow = InstalledAppFlow.from_client_secrets_file("client_secret.json", SCOPES)
    creds = flow.run_local_server(port=0)

    print("\n\n=== SAVE THESE AS GITHUB SECRETS ===")
    print(f"YT_CLIENT_ID={creds.client_id}")
    print(f"YT_CLIENT_SECRET={creds.client_secret}")
    print(f"YT_REFRESH_TOKEN={creds.refresh_token}")
    print("=====================================\n")


if __name__ == "__main__":
    main()
