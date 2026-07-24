# YouTube Shorts Automation (100% Free - GitHub Actions)

Ye automation kisi bhi YouTube channel ke naye video ko monitor karta hai, uske best
scenes AI se dhundta hai, unko Shorts (9:16) mein clip karta hai, aur title/description/tags
ke saath aapke channel par auto-upload kar deta hai.

## Kaise kaam karta hai
1. Har 15 min mein source channel ki RSS feed check hoti hai
2. Naya video milne par: download -> transcript (Whisper) -> AI highlights (Groq) -> clip (ffmpeg) -> upload
3. Poora kaam GitHub Actions ke free runners par hota hai, koi server/PC 24/7 on nahi rakhna

---

## SETUP STEPS (ek baar karna hai)

### Step 1: Repo GitHub par upload karo
1. GitHub par naya repo banao (public rakhna - free unlimited Actions minutes milte hain)
2. Ye saari files usme push kar do

### Step 2: Source channel ID nikalo
Jis channel ke videos monitor karne hain uska Channel ID chahiye:
- Channel ke "About" page par jao -> "Share channel" -> "Copy channel ID"
- Format aisa dikhega: `UCxxxxxxxxxxxxxxxxxxxxxx`

### Step 3: Groq API key (free) lo
1. https://console.groq.com par jao, free sign up karo (no credit card)
2. API Keys section se ek key generate karo

### Step 4: YouTube upload ke liye Google Cloud setup
1. https://console.cloud.google.com par naya project banao
2. "APIs & Services" -> "Library" -> "YouTube Data API v3" ko enable karo
3. "Credentials" -> "Create Credentials" -> "OAuth Client ID" -> type: **Desktop app**
4. `client_secret.json` download karo
5. Apne laptop par (jahan Python installed hai):
   ```
   pip install google-auth-oauthlib
   python scripts/get_youtube_token.py
   ```
   (client_secret.json ko scripts/ folder mein rakh lena isse pehle)
6. Browser khulega, apne UPLOAD wale channel ke account se login karo
7. Terminal mein `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN` print hoga - inhe copy kar lo

### Step 5: GitHub Secrets add karo
Repo -> Settings -> Secrets and variables -> Actions -> "New repository secret":

| Secret name | Value |
|---|---|
| `SOURCE_CHANNEL_ID` | Step 2 wala channel ID |
| `GROQ_API_KEY` | Step 3 wali key |
| `YT_CLIENT_ID` | Step 4 se |
| `YT_CLIENT_SECRET` | Step 4 se |
| `YT_REFRESH_TOKEN` | Step 4 se |

### Step 6: Test run
Repo -> Actions tab -> "YouTube Shorts Automation" -> "Run workflow" (manual trigger).
Logs check karo ki sab steps pass ho rahe hain.

---

## Important Notes
- **Permission:** Chunki source channel aapka nahi hai, uski permission likhit (email/agreement) mein rakhna - future disputes se bachne ke liye.
- **Privacy setting:** Abhi uploads seedha "public" jaate hain. Agar pehle khud review karna chahte ho, `scripts/upload_shorts.py` mein `privacyStatus` ko `"private"` kar do, phir manually publish karo.
- **Cost:** Sab kuch free hai. Sirf agar bahut zyada videos/din process karoge (Groq/Actions ki free limits se zyada), tab thoda cost aa sakta hai - lekin normal use (1-2 videos/din) mein free hi rahega.
- **Whisper model size:** Lambe videos (1+ hour) par transcription slow ho sakti hai. `scripts/transcribe.py` mein `model_size="small"` ko `"base"` kar dena speed ke liye.
- **Copyright/ToS:** Reused content ke liye YouTube ki Shorts/reuse policies follow karna - especially credit dena original creator ko description mein.

## File Structure
```
.github/workflows/automation.yml   - schedule/trigger
scripts/check_new_video.py         - RSS check
scripts/pipeline.py                - main orchestrator
scripts/transcribe.py              - Whisper transcription
scripts/find_highlights.py         - AI highlight detection + metadata
scripts/make_clips.py              - ffmpeg cut + vertical crop
scripts/upload_shorts.py           - YouTube upload
scripts/get_youtube_token.py       - one-time local OAuth helper
requirements.txt
```
