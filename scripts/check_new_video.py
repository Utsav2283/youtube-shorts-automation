name: YouTube Shorts Automation

on:
  schedule:
    - cron: "*/15 * * * *"
  workflow_dispatch:

permissions:
  contents: write

jobs:
  check-and-process:
    runs-on: ubuntu-latest
    timeout-minutes: 350

    steps:
      - name: Checkout repository
        uses: actions/checkout@v4

      - name: Set up Python
        uses: actions/setup-python@v5
        with:
          python-version: "3.11"

      - name: Install FFmpeg and Node.js
        run: |
          sudo apt-get update
          sudo apt-get install -y ffmpeg nodejs npm

      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install -r requirements.txt
          python -m pip install --upgrade yt-dlp

      - name: Show versions
        run: |
          python --version
          yt-dlp --version
          ffmpeg -version
          node --version
          npm --version

      - name: Create cookies.txt
        run: |
          cat << 'EOF' > cookies.txt
          ${{ secrets.YT_COOKIES }}
          EOF

      - name: Check for new video
        id: check
        env:
          SOURCE_CHANNEL_ID: ${{ secrets.SOURCE_CHANNEL_ID }}
        run: |
          python scripts/check_new_video.py

      - name: Debug yt-dlp formats
        if: steps.check.outputs.new_video == 'true'
        run: |
          echo "Video URL: ${{ steps.check.outputs.video_url }}"
          yt-dlp --cookies cookies.txt -F "${{ steps.check.outputs.video_url }}"

      - name: Run pipeline
        if: steps.check.outputs.new_video == 'true'
        env:
          GROQ_API_KEY: ${{ secrets.GROQ_API_KEY }}
          YT_CLIENT_ID: ${{ secrets.YT_CLIENT_ID }}
          YT_CLIENT_SECRET: ${{ secrets.YT_CLIENT_SECRET }}
          YT_REFRESH_TOKEN: ${{ secrets.YT_REFRESH_TOKEN }}
          MAX_CLIPS_PER_VIDEO: "3"
        run: |
          python scripts/pipeline.py "${{ steps.check.outputs.video_url }}" "${{ steps.check.outputs.video_id }}"

      - name: Commit updated state
        if: steps.check.outputs.new_video == 'true'
        run: |
          git config user.name "github-actions[bot]"
          git config user.email "github-actions[bot]@users.noreply.github.com"
          git add state/last_video_id.txt
          git commit -m "Processed ${{ steps.check.outputs.video_id }}" || echo "Nothing to commit"
          git push
