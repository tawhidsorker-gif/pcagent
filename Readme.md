# Pcagent — Gemini + Cloudflare + Pollinations AI (Windows Desktop)

## How to Run
1. Upload `main.py`, `requirements.txt`, `README.md` (and optionally `logo.jpg`, `icon.png`, or `icon.ico` for a custom app icon) to the root folder of your GitHub repository.
2. Place `build-windows-exe.yml` at `.github/workflows/build-windows-exe.yml`.
3. Open the **Actions** tab on GitHub, wait for the **Build Windows EXE** workflow to finish, and download `ItachiGamingAi-V1.0.1-Windows` from **Artifacts** to get `ItachiGamingAi-V1.0.1.exe`.
   - Alternatively, you can run it directly with Python 3.11+ using `pip install -r requirements.txt` and `python main.py`.
4. On first launch, the app will ask for your **Gemini API Key**, **Cloudflare API Token/Account ID**, and **Pollinations API Key** (with a **Skip** button and a subtle **Offline** label beside it at the bottom).
5. Chat in Bengali, English, or Banglish—for example: *"ekta biraler chobi banao"* or *"search a song on YouTube"*.

## Architecture
- `main.py`: Full Windows desktop application (Tkinter UI, first-launch onboarding, Gemini/Cloudflare chat, Pollinations AI image & video generation, file saving, and PC commands)
- `requirements.txt`: Required Python dependencies (`requests`, `pillow`, `pyttsx3`, `psutil`)
- `.github/workflows/build-windows-exe.yml`: GitHub Actions workflow that automatically builds `ItachiGamingAi-V1.0.1.exe` (with custom icon support) on `windows-latest`
- `~/.itachi_gaming_ai/config.json`: Stores API keys and onboarding state locally on your PC

## ⚠️ Important Notes
- Your API keys are saved locally in `~/.itachi_gaming_ai/config.json` on your computer; intended for personal use.
- If **Windows Defender SmartScreen** appears the first time you open the `.exe`, click **More info → Run anyway**.
- Pollinations AI video models require Paid balance permission enabled on your `sk_...` key at `enter.pollinations.ai` (Quest-only keys may return HTTP 402 for video requests).

## Running with Cloudflare (Alternative to Gemini Key)
Providing **either** Gemini or Cloudflare in Settings (`⚙`) is enough. If both are configured, Gemini is used first for chat and Q&A, with Cloudflare as fallback.
1. Open the Cloudflare Dashboard and copy your **Account ID** (found in the Workers & Pages sidebar/overview).
2. Go to **My Profile → API Tokens → Create Token**, select the **Workers AI** template, and copy the token.
3. Enter your **Cloudflare API Token** and **Cloudflare Account ID** in Settings and save.

## Image & Video Generation with Pollinations AI
- **Image Generation & Editing:** Asking to generate an image or attaching a photo via `+ ছবি` with an edit prompt uses Pollinations AI and displays a **`⬇ ডাউনলোড`** button below the generated image.
- **Video Generation:** Asking to create a video (text-to-video or image-to-video) generates an `.mp4` file with **`▶ ভিডিও চালান`** (play in default media player) and **`⬇ ভিডিও সেভ করুন`** (save to disk) buttons.

## What's New (V1.0.1) — Pcagent (Itachi Gaming Ai)
### 1) Banglish Understanding & Bengali Replies
- Understands Bengali, English, and **Banglish** (e.g., *"tomake ke baniyeche"*, *"ekta chobi banao"*, *"battery koto"*) and replies in Bengali after generating images or videos.
- When asked who created it, replies: **Tawhid Sarkar (তৌহিদ সরকার)**.

### 2) Silent In-App Reading & Minimized Voice Mode (`🔇` / `🔊`)
- Stays **muted (`🔇`)** by default while the app window is open so you can read responses silently.
- Click the **`🔇`** button in the bottom bar to toggle **`🔊`** and hear replies aloud inside the app.
- When the app is **minimized**, voice output via Windows TTS (`pyttsx3`) automatically activates so you can hear answers hands-free.

### 3) PC Commands & Custom App Icon
- Opens YouTube/web searches in your default browser and checks laptop/PC battery status via `psutil`.
- Placing `logo.jpg`, `icon.png`, or `icon.ico` in the repository root automatically converts and embeds it as the icon for `ItachiGamingAi-V1.0.1.exe` during the GitHub Actions build.
