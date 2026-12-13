<div align="center">

<img src="https://raw.githubusercontent.com/tawhidsorker-gif/pcagent/main/logo.jpg" alt="Itachi Gaming Ai Logo" width="240" />

Itachi Gaming Ai

Next-Gen Multi-AI Desktop & Mobile Assistant — Zero API Key Setup Required

Created by Tawhid Sarkar

<a href="https://github.com/tawhidsorker-gif/pcagent/releases/tag/V1.0.1"><img src="https://img.shields.io/badge/Itachi%20Gaming%20Ai-Download%20EXE-7C3AED?style=for-the-badge&logo=windows&logoColor=white" alt="Itachi Gaming Ai" /></a>
 
<a href="https://itachi-ai.t25338774.workers.dev"><img src="https://img.shields.io/badge/Launch-Web%20App-A8C7FA?style=for-the-badge&logo=googlechrome&logoColor=131314" alt="Launch Web App" /></a>

</div>

Overview

Itachi Gaming Ai (Pcagent) is a fast, cloud-powered AI assistant created by Tawhid Sarkar—designed with a sleek Gemini Dark UI and zero API key setup. Simply sign in with your Google or Microsoft account (or start chatting right away) across Windows, Android, and Web with permanent local chat storage in App Mode.

Key Features

Zero API Keys Needed: Works out of the box—no Gemini, Cloudflare, or third-party API keys to configure.

3 Dedicated Work Modes (Top-Left Dropdown):

💬 Normal: Smart Q&A, multilingual chat (Bengali, English, Banglish, Hindi, Arabic & 16+ UI languages), and image/file analysis.

🎨 Image: AI image generation and photo editing (Premium).

📄 File: Instant creation and download of PDF (.pdf), Word (.docx), Excel (.xlsx), and Text (.txt) documents.

🔊 Live Voice & Camera Mode (App Exclusive): Real-time voice conversation with camera support and Male / Female neural voice options inside the Desktop & Android apps.

💾 Permanent Local App Storage: Chats are saved directly on your PC or phone in App Mode—never lost on restart.

🎬 Video Generation: Coming Soon.

Free vs. Premium Access

Free Tier: Unlimited general Q&A, multilingual assistance, and everyday chat.

Premium (I.G Premium): Unlocks AI Image Generation, Photo Editing, Full Code Generation, and the I.G Premium mode inside Settings.

Want Premium Access?

Contact Tawhid Sarkar directly via tawhid.cc.cc or email t25338774@gmail.com to activate Premium on your account.

🚀 Run Without Downloading (Windows PowerShell)

Copy and paste this command into Windows PowerShell to launch Itachi Gaming Ai directly as a desktop app (zero security warnings, with local chat storage enabled):

Start-Process msedge '--app=https://itachi-ai.t25338774.workers.dev/?app=1'


(To also add permanent Desktop & Start Menu icons via PowerShell:)

$u='https://itachi-ai.t25338774.workers.dev/?app=1'; $s=(New-Object -ComObject WScript.Shell); foreach($d in @([Environment]::GetFolderPath('Desktop'), "$env:APPDATA\Microsoft\Windows\Start Menu\Programs")){$sc=$s.CreateShortcut("$d\Itachi Gaming AI.lnk"); $sc.TargetPath='msedge.exe'; $sc.Arguments="--app=$u"; $sc.Save()}; Start-Process msedge "--app=$u"


Windows EXE Installation

Click the Download EXE button above to download ItachiGamingAi.exe from the latest release (or download from Actions → Artifacts).

Double-click ItachiGamingAi.exe on Windows. (If Windows Defender SmartScreen appears, click More info → Run anyway; on Windows 11 with Smart App Control enabled, use the PowerShell launch command above or install via Microsoft Store once published.)

Sign in with Google or Microsoft and start using Itachi Gaming Ai immediately—no API keys required.

Helpline, Premium & Contact

Need Premium access, support, or have questions? Reach out anytime:

Developer: Tawhid Sarkar

Website / Contact: tawhid.cc.cc

Email: t25338774@gmail.com
