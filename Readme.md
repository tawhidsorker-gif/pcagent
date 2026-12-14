<div align="center">

<img src="https://raw.githubusercontent.com/tawhidsorker-gif/pcagent/main/logo.jpg" alt="Itachi Gaming Ai Logo" width="240" />

# Itachi Gaming Ai
**Smart Windows, Android & Web AI Assistant — Multilingual Support, Image Editing, File Generation & Live Voice**

Created by **Tawhid Sarkar**

<a href="https://github.com/tawhidsorker-gif/pcagent/releases/tag/V1.0.1"><img src="https://img.shields.io/badge/Itachi%20Gaming%20Ai-Download-7C3AED?style=for-the-badge&logo=windows&logoColor=white" alt="Itachi Gaming Ai" /></a>
&nbsp;
<a href="https://itachi-ai.t25338774.workers.dev"><img src="https://img.shields.io/badge/Use%20Now-In%20Web-A8C7FA?style=for-the-badge&logo=googlechrome&logoColor=131314" alt="Use Now In Web" /></a>

</div>

---

## Overview

**Itachi Gaming Ai** (**Pcagent**) is a modern, cloud-powered AI assistant developed by **Tawhid Sarkar** with a sleek Gemini Dark interface. It works out of the box with **zero API key setup**—supporting Bengali, English, Banglish, Hindi, Arabic, and 16+ interface languages. You can sign in seamlessly with **Google** or **Microsoft** across Windows, Android, and Web, with permanent local chat storage in App Mode.

---

## Core Capabilities

- **Zero API Key Setup:** Ready to use immediately after opening—no external API keys or manual configuration needed.
- **Three Dedicated Work Modes (Top-Left Dropdown):**
  - **💬 Normal Mode:** Fast Q&A, multilingual conversations, and image or document analysis without accidentally triggering image generation.
  - **🎨 Image Mode:** Generates original AI images and edits uploaded photos with a built-in download button *(Premium)*.
  - **📄 File Mode:** Instantly creates and downloads **PDF (`.pdf`)**, **Word (`.docx`)**, **Excel (`.xlsx`)**, and **Text (`.txt`)** files directly from your prompt.
- **App-Exclusive Live Voice & Camera Mode:** Talk directly with Itachi Gaming Ai in real time using your microphone and camera inside the Windows Desktop and Android apps, complete with **Male / Female** neural voice options.
- **Permanent Local App Storage:** In App Mode (`?app=1`), your entire chat history stays saved securely on your PC or phone—even after restarting.
- **Video Generation:** *Coming Soon.*

---

## Free vs. Premium (`I.G Premium`)

- **Free Access:** Includes unlimited Q&A, general conversations, multilingual support, document/file generation (`PDF`, `DOCX`, `XLSX`, `TXT`), and app-exclusive Live Voice.
- **Premium Access (`I.G Premium`):** Unlocks **AI Image Generation**, **Photo Editing**, **Full Code Generation**, and the **I.G Premium** mode inside **Settings**.

> **Want to upgrade to Premium?**  
> Contact **Tawhid Sarkar** directly via **[tawhid.cc.cc](https://tawhid.cc.cc)** or email **[t25338774@gmail.com](mailto:t25338774@gmail.com)** to activate **Premium** on your account.

---

## 🚀 Use without install the app

Copy and paste this command into **Windows PowerShell** (using the copy button on the right) to launch **Itachi Gaming Ai** directly as a desktop app with local chat storage enabled:

```powershell
Start-Process "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe" -ArgumentList "--app=https://itachi-ai.t25338774.workers.dev/?app=1"
```

---

## ⚡ Permanent Install (PowerShell — Run as Administrator)

Open **Windows PowerShell as Administrator**, paste the command below, and press **Enter** to permanently install **Itachi Gaming Ai** (with Desktop & Start Menu shortcuts):

```powershell
$d = "$env:LOCALAPPDATA\ItachiGamingAi"
New-Item -ItemType Directory -Force -Path $d | Out-Null
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
  winget install -e --id Python.Python.3.12 --silent --accept-package-agreements --accept-source-agreements
  $env:Path = [System.Environment]::GetEnvironmentVariable('Path','Machine') + ';' + [System.Environment]::GetEnvironmentVariable('Path','User')
}
Invoke-WebRequest -Uri "[https://raw.githubusercontent.com/tawhidsorker-gif/pcagent/main/main.py](https://raw.githubusercontent.com/tawhidsorker-gif/pcagent/main/main.py)" -OutFile "$d\main.py"
python -m pip install --quiet --upgrade pywebview
$pw = (Get-Command pythonw -ErrorAction SilentlyContinue).Source
if (-not $pw) { $pw = (Get-Command python).Source }$ws = New-Object -ComObject WScript.Shell
foreach ($p in @("$env:USERPROFILE\Desktop\Itachi Gaming AI.lnk", "$env:APPDATA\Microsoft\Windows\Start Menu\Programs\Itachi Gaming AI.lnk")) {
  $s =$ws.CreateShortcut($p)$s.TargetPath = $pw$s.Arguments = "`"$d\main.py`""
  $s.WorkingDirectory = $d$s.Save()
}
Start-Process $pw -ArgumentList "`"$d\main.py`""

---

## Installation & Setup

1. Click the **Itachi Gaming Ai** download button above to open the release page and download **`ItachiGamingAi.exe`** (or download it from the **Actions → Artifacts** tab).
2. Double-click `ItachiGamingAi.exe` on Windows. If **Windows Defender SmartScreen** appears, click **More info → Run anyway** *(or use the **Use without install the app** PowerShell command above if Smart App Control is enabled on Windows 11)*.
3. Open **Itachi Gaming Ai**, sign in with your **Google** or **Microsoft** account, and start chatting immediately—no API keys required.

---

## Helpline & Contact

Need help, support, or want to activate **Premium** on your account? Reach out through any of the channels below
