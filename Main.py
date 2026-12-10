import base64
import ctypes
import io
import json
import os
import queue
import re
import shutil
import subprocess
import threading
import time
import urllib.parse
import webbrowser
from pathlib import Path
from tkinter import filedialog, messagebox
import tkinter as tk
from tkinter import ttk

import requests
from PIL import Image, ImageTk

try:
    import pyttsx3
except Exception:
    pyttsx3 = None

try:
    import psutil
except Exception:
    psutil = None

APP_NAME = "Itachi Gaming Ai"
APP_VERSION = "V1.0.1"
CREATOR_NAME = "Tawhid Sarkar (তৌহিদ সরকার)"

DATA_DIR = Path.home() / ".itachi_gaming_ai"
CFG_FILE = DATA_DIR / "config.json"
MEDIA_DIR = DATA_DIR / "media"
DATA_DIR.mkdir(parents=True, exist_ok=True)
MEDIA_DIR.mkdir(parents=True, exist_ok=True)

SYSTEM_PROMPT = (
    "আপনার নাম Itachi Gaming Ai। আপনি ব্যবহারকারীর Windows কম্পিউটারে চলা একটি সহায়ক এআই সহকারী।\n"
    "আপনাকে তৈরি করেছেন Tawhid Sarkar (তৌহিদ সরকার)। কেউ যদি জিজ্ঞেস করে আপনাকে কে বানিয়েছে "
    "বা আপনার নির্মাতা/ডেভেলপার কে, তাহলে অবশ্যই বলবেন \"আমাকে Tawhid Sarkar (তৌহিদ সরকার) বানিয়েছেন।\"\n"
    "সবসময় বাংলায় কথা বলবেন, ছোট, সহজ ও বন্ধুত্বপূর্ণ বাক্যে (ব্যবহারকারী শুধু ইংরেজি চাইলে ইংরেজিতে)। "
    "ব্যবহারকারী বাংলা, ইংরেজি বা বাংলিশ (যেমন 'ekta biraler chobi banao', 'youtube e gaan chalao', "
    "'tomake ke baniyeche', 'battery koto') যেকোনোভাবে লিখতে পারেন — বাংলিশ অর্থ বুঝে উত্তর বাংলায় দেবেন।"
)


def load_cfg() -> dict:
    if CFG_FILE.exists():
        try:
            return json.loads(CFG_FILE.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {
        "gemini_key": "",
        "cf_token": "",
        "cf_account": "",
        "pollinations_key": "",
        "onboarding_done": False,
    }


def save_cfg(cfg: dict) -> None:
    CFG_FILE.write_text(json.dumps(cfg, ensure_ascii=False, indent=2), encoding="utf-8")


def translate_prompt_to_english(cfg: dict, prompt: str, is_edit: bool = False) -> str:
    if all(ord(c) < 128 for c in prompt):
        return prompt
    instruction = (
        f"Translate this image editing instruction into a clear English prompt. Output ONLY the English prompt:\n{prompt}"
        if is_edit
        else f"Translate this request into a vivid English generation prompt. Output ONLY the English prompt:\n{prompt}"
    )
    g_key = cfg.get("gemini_key", "").strip()
    if g_key:
        try:
            r = requests.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={g_key}",
                json={"contents": [{"parts": [{"text": instruction}]}]},
                timeout=20,
            )
            if r.ok:
                txt = (
                    r.json()
                    .get("candidates", [{}])[0]
                    .get("content", {})
                    .get("parts", [{}])[0]
                    .get("text", "")
                    .strip()
                )
                if txt:
                    return txt.strip('"\'. ')
        except Exception:
            pass

    p_key = cfg.get("pollinations_key", "").strip()
    if p_key:
        try:
            enc = urllib.parse.quote(instruction, safe="")
            r = requests.get(
                f"https://gen.pollinations.ai/text/{enc}",
                headers={"Authorization": f"Bearer {p_key}"},
                timeout=20,
            )
            if r.ok and r.text.strip():
                return r.text.strip().strip('"\'. ')
        except Exception:
            pass
    return prompt


def is_video_request(text: str) -> bool:
    low = text.lower()
    return bool(
        re.search(
            r"(ভিডিও.{0,20}(বানা|বানিয়ে|বানিয়ে|তৈরি|কর)|video.{0,15}(bana|banao|banie|baniye|toiri|kor|dao|make|create|generate)|generate.{0,10}video|create.{0,10}video|make.{0,10}video|animate.{0,10}(image|photo|this|chobi))",
            low,
        )
    )


def is_image_request(text: str) -> bool:
    low = text.lower()
    return bool(
        re.search(
            r"(ছবি.{0,20}(বানা|বানিয়ে|বানিয়ে|তৈরি|আঁক|এঁকে|এডিট)|ইমেজ.{0,15}(বানা|বানিয়ে|বানিয়ে|তৈরি|এডিট)|বানিয়ে দাও|বানিয়ে দাও|তৈরি করে দাও|(chobi|chhobi|pic|photo|image).{0,18}(bana|banao|banie|baniye|toiri|aak|ako|edit|dao)|(bana|banao|banie|baniye|toiri).{0,15}(chobi|chhobi|pic|photo|image)|generate.{0,10}image|create.{0,10}image|make.{0,10}image|edit.{0,10}(image|photo)|draw a )",
            low,
        )
    )


class ItachiApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title(f"{APP_NAME} ({APP_VERSION})")
        self.geometry("860x680")
        self.minsize(700, 560)
        self.configure(bg="#131314")

        self.cfg = load_cfg()
        self.in_app_voice = False  # অ্যাপের ভেতরে ডিফল্ট নীরব; নিচের বাটনে ক্লিক করলে কথা বলবে
        self.is_minimized = False
        self.attached_image: Path | None = None
        self.history: list[dict] = []
        self.img_refs: list[ImageTk.PhotoImage] = []

        self.tts_queue: queue.Queue[str | None] = queue.Queue()
        self.tts_engine = None
        threading.Thread(target=self._tts_worker, daemon=True).start()

        self.bind("<Unmap>", self._on_window_state)
        self.bind("<Map>", self._on_window_state)

        self._build_ui()
        if not self.cfg.get("onboarding_done", False):
            self._show_onboarding()

    def _on_window_state(self, _event=None) -> None:
        self.is_minimized = self.state() == "iconic"

    def _should_speak(self) -> bool:
        return self.is_minimized or self.in_app_voice

    def _tts_worker(self) -> None:
        if pyttsx3 is None:
            return
        try:
            self.tts_engine = pyttsx3.init()
            self.tts_engine.setProperty("rate", 165)
        except Exception:
            self.tts_engine = None
            return
        while True:
            text = self.tts_queue.get()
            if text is None:
                continue
            try:
                if self._should_speak() and self.tts_engine is not None:
                    self.tts_engine.say(text)
                    self.tts_engine.runAndWait()
            except Exception:
                pass

    def speak(self, text: str) -> None:
        if not self._should_speak():
            return
        clean = re.sub(r"[*_`#🎨🎬⬇]", "", text).strip()
        if clean:
            self.tts_queue.put(clean[:500])

    def silence_now(self) -> None:
        while not self.tts_queue.empty():
            try:
                self.tts_queue.get_nowait()
            except Exception:
                break
        if self.tts_engine is not None:
            try:
                self.tts_engine.stop()
            except Exception:
                pass

    def _build_ui(self) -> None:
        # Top bar
        top = tk.Frame(self, bg="#1E1F20", height=54)
        top.pack(fill="x")
        tk.Label(
            top,
            text=f"  {APP_NAME}  {APP_VERSION}",
            bg="#1E1F20",
            fg="#E3E3E3",
            font=("Segoe UI", 13, "bold"),
        ).pack(side="left", padx=10, pady=12)

        tk.Button(
            top,
            text="⚙ সেটিংস",
            bg="#2B2C2E",
            fg="#A8C7FA",
            relief="flat",
            font=("Segoe UI", 10),
            padx=12,
            pady=4,
            command=self._open_settings,
        ).pack(side="right", padx=12, pady=10)

        # Chat area
        chat_wrap = tk.Frame(self, bg="#131314")
        chat_wrap.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(chat_wrap, bg="#131314", highlightthickness=0)
        scrollbar = ttk.Scrollbar(chat_wrap, orient="vertical", command=self.canvas.yview)
        self.msg_frame = tk.Frame(self.canvas, bg="#131314")
        self.msg_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")),
        )
        self.canvas_window = self.canvas.create_window((0, 0), window=self.msg_frame, anchor="nw")
        self.canvas.bind(
            "<Configure>",
            lambda e: self.canvas.itemconfig(self.canvas_window, width=e.width),
        )
        self.canvas.configure(yscrollcommand=scrollbar.set)
        self.canvas.pack(side="left", fill="both", expand=True, padx=(12, 0), pady=8)
        scrollbar.pack(side="right", fill="y")

        # Attachment strip
        self.attach_lbl = tk.Label(
            self, text="", bg="#1E1F20", fg="#A8C7FA", font=("Segoe UI", 9), anchor="w", padx=14
        )

        # Bottom bar
        bottom = tk.Frame(self, bg="#1E1F20", pady=10, padx=12)
        bottom.pack(fill="x")

        tk.Button(
            bottom,
            text="+ ছবি",
            bg="#2B2C2E",
            fg="#E3E3E3",
            relief="flat",
            font=("Segoe UI", 10),
            padx=10,
            pady=6,
            command=self._pick_image,
        ).pack(side="left", padx=(0, 6))

        self.voice_btn = tk.Button(
            bottom,
            text="🔇",
            bg="#2B2C2E",
            fg="#9AA0A6",
            relief="flat",
            font=("Segoe UI", 11),
            padx=10,
            pady=5,
            command=self._toggle_voice,
        )
        self.voice_btn.pack(side="left", padx=(0, 8))

        self.input_var = tk.StringVar()
        entry = tk.Entry(
            bottom,
            textvariable=self.input_var,
            bg="#2B2C2E",
            fg="#E3E3E3",
            insertbackground="#E3E3E3",
            relief="flat",
            font=("Segoe UI", 11),
        )
        entry.pack(side="left", fill="x", expand=True, ipady=8, padx=(0, 8))
        entry.bind("<Return>", lambda _e: self._on_send())

        tk.Button(
            bottom,
            text="পাঠান",
            bg="#A8C7FA",
            fg="#062E6F",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=16,
            pady=6,
            command=self._on_send,
        ).pack(side="right")

        self._add_bubble(
            "assistant",
            "হ্যালো! আমি Itachi Gaming Ai। বাংলা, ইংরেজি বা বাংলিশে প্রশ্ন করুন, ছবি/ভিডিও বানাতে বলুন বা অ্যাপ খুলতে বলুন।",
        )

    def _toggle_voice(self) -> None:
        self.in_app_voice = not self.in_app_voice
        if self.in_app_voice:
            self.voice_btn.configure(text="🔊", fg="#A8C7FA", bg="#333537")
        else:
            self.voice_btn.configure(text="🔇", fg="#9AA0A6", bg="#2B2C2E")
            self.silence_now()

    def _pick_image(self) -> None:
        p = filedialog.askopenfilename(
            title="ছবি নির্বাচন করুন",
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.webp")],
        )
        if p:
            self.attached_image = Path(p)
            self.attach_lbl.configure(text=f"📷 সংযুক্ত ছবি: {self.attached_image.name}  (এডিট বা ভিডিওর জন্য প্রম্পট লিখুন)")
            self.attach_lbl.pack(fill="x", before=self.voice_btn.master)

    def _add_bubble(self, role: str, text: str, image_path: Path | None = None, video_path: Path | None = None) -> None:
        row = tk.Frame(self.msg_frame, bg="#131314")
        row.pack(fill="x", pady=6, padx=8)
        is_user = role == "user"
        bg = "#282A2C" if is_user else "#1E1F20"
        anchor = "e" if is_user else "w"

        card = tk.Frame(row, bg=bg, padx=12, pady=8)
        card.pack(anchor=anchor)

        if image_path and image_path.exists():
            try:
                im = Image.open(image_path)
                im.thumbnail((340, 340))
                tk_img = ImageTk.PhotoImage(im)
                self.img_refs.append(tk_img)
                tk.Label(card, image=tk_img, bg=bg).pack(anchor="w", pady=(0, 6))
                if not is_user:
                    tk.Button(
                        card,
                        text="⬇ ডাউনলোড",
                        bg="#2B2C2E",
                        fg="#A8C7FA",
                        relief="flat",
                        font=("Segoe UI", 9, "bold"),
                        padx=10,
                        pady=3,
                        command=lambda p=image_path: self._save_file_as(p, "image"),
                    ).pack(anchor="w", pady=(0, 6))
            except Exception:
                pass

        if video_path and video_path.exists():
            tk.Button(
                card,
                text=f"▶ {video_path.name} — ভিডিও চালান",
                bg="#2B2C2E",
                fg="#A8C7FA",
                relief="flat",
                font=("Segoe UI", 10, "bold"),
                padx=12,
                pady=6,
                command=lambda p=video_path: os.startfile(str(p)) if os.name == "nt" else webbrowser.open(p.as_uri()),
            ).pack(anchor="w", pady=(0, 4))
            tk.Button(
                card,
                text="⬇ ভিডিও সেভ করুন",
                bg="#2B2C2E",
                fg="#E3E3E3",
                relief="flat",
                font=("Segoe UI", 9),
                padx=10,
                pady=3,
                command=lambda p=video_path: self._save_file_as(p, "video"),
            ).pack(anchor="w", pady=(0, 6))

        if text:
            tk.Label(
                card,
                text=text,
                bg=bg,
                fg="#E3E3E3",
                font=("Segoe UI", 10),
                wraplength=560,
                justify="left",
            ).pack(anchor="w")

        self.canvas.update_idletasks()
        self.canvas.yview_moveto(1.0)

    def _save_file_as(self, src: Path, kind: str) -> None:
        ext = src.suffix or (".png" if kind == "image" else ".mp4")
        dest = filedialog.asksaveasfilename(
            initialfile=src.name,
            defaultextension=ext,
            filetypes=[(f"{kind.title()} file", f"*{ext}"), ("All files", "*.*")],
        )
        if dest:
            shutil.copy2(src, dest)
            messagebox.showinfo(APP_NAME, "ফাইল সেভ হয়েছে!")

    def _on_send(self) -> None:
        text = self.input_var.get().strip()
        if not text and not self.attached_image:
            return
        self.input_var.set("")
        src_img = self.attached_image
        self.attached_image = None
        self.attach_lbl.pack_forget()

        self._add_bubble("user", text, image_path=src_img)
        threading.Thread(target=self._handle_query, args=(text, src_img), daemon=True).start()

    def _handle_query(self, text: str, src_img: Path | None) -> None:
        if is_video_request(text):
            self._run_pollinations_video(text, src_img)
            return
        if is_image_request(text) or src_img is not None:
            self._run_pollinations_image(text, src_img)
            return

        # Windows quick commands (Banglish / Bengali / English)
        low = text.lower()
        if any(k in low for k in ["youtube", "ইউটিউব"]) and any(k in low for k in ["search", "সার্চ", "khulo", "খোল", "gaan", "গান", "chalao"]):
            q = re.sub(r"(youtube|ইউটিউবে|ইউটিউব|search|সার্চ|করো|করে|দাও|khulo|খোল|chalao|e )", " ", text, flags=re.I).strip()
            webbrowser.open(f"https://www.youtube.com/results?search_query={urllib.parse.quote(q or text)}")
            msg = "ইউটিউবে সার্চ খুলে দিয়েছি।"
            self.after(0, lambda: self._add_bubble("assistant", msg))
            self.speak(msg)
            return

        if any(k in low for k in ["battery", "ব্যাটারি"]) and psutil is not None:
            b = psutil.sensors_battery()
            msg = f"আপনার ল্যাপটপ/পিসির ব্যাটারি এখন {b.percent}%।" if b else "এই পিসিতে ব্যাটারি তথ্য পাওয়া যায়নি।"
            self.after(0, lambda: self._add_bubble("assistant", msg))
            self.speak(msg)
            return

        reply = self._chat_reply(text)
        self.after(0, lambda: self._add_bubble("assistant", reply))
        self.speak(reply)

    def _chat_reply(self, text: str) -> str:
        # Creator identity shortcut in offline/fallback
        low = text.lower()
        g_key = self.cfg.get("gemini_key", "").strip()
        cf_tok = self.cfg.get("cf_token", "").strip()
        cf_acc = self.cfg.get("cf_account", "").strip()

        if g_key:
            try:
                r = requests.post(
                    f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={g_key}",
                    json={
                        "systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]},
                        "contents": [{"role": "user", "parts": [{"text": text}]}],
                    },
                    timeout=30,
                )
                if r.ok:
                    ans = (
                        r.json()
                        .get("candidates", [{}])[0]
                        .get("content", {})
                        .get("parts", [{}])[0]
                        .get("text", "")
                        .strip()
                    )
                    if ans:
                        return ans
            except Exception:
                pass

        if cf_tok and cf_acc:
            try:
                r = requests.post(
                    f"https://api.cloudflare.com/client/v4/accounts/{cf_acc}/ai/run/@cf/meta/llama-3.3-70b-instruct-fp8-fast",
                    headers={"Authorization": f"Bearer {cf_tok}"},
                    json={
                        "messages": [
                            {"role": "system", "content": SYSTEM_PROMPT},
                            {"role": "user", "content": text},
                        ]
                    },
                    timeout=30,
                )
                if r.ok:
                    ans = r.json().get("result", {}).get("response", "").strip()
                    if ans:
                        return ans
            except Exception:
                pass

        if any(k in low for k in ["কে বানিয়েছে", "ke baniyeche", "creator", "developer", "বানাইছে"]):
            return f"আমাকে {CREATOR_NAME} বানিয়েছেন।"
        return "অনলাইনে কথা বলতে সেটিংস থেকে Gemini বা Cloudflare API Key যোগ করুন।"

    def _upload_pollinations(self, p_key: str, img_path: Path) -> str | None:
        raw = img_path.read_bytes()
        r = requests.post(
            "https://media.pollinations.ai/upload",
            headers={"Authorization": f"Bearer {p_key}", "X-File-Name": img_path.name, "Content-Type": "image/jpeg"},
            data=raw,
            timeout=30,
        )
        if r.ok:
            j = r.json()
            return j.get("url") or (f"https://media.pollinations.ai/{j['id']}" if j.get("id") else None)
        return None

    def _run_pollinations_image(self, prompt: str, src_img: Path | None) -> None:
        p_key = self.cfg.get("pollinations_key", "").strip()
        if not p_key:
            self.after(0, lambda: self._add_bubble("assistant", "⚠ ছবি বানাতে বা এডিট করতে সেটিংস থেকে Pollinations API Key যোগ করুন।"))
            return
        eng = translate_prompt_to_english(self.cfg, prompt, is_edit=src_img is not None)
        enc = urllib.parse.quote(eng, safe="")
        img_param = ""
        models = ["flux", "zimage"]
        if src_img is not None:
            url = self._upload_pollinations(p_key, src_img)
            if not url:
                self.after(0, lambda: self._add_bubble("assistant", "⚠ Pollinations-এ ছবি আপলোড করা যায়নি।"))
                return
            img_param = f"&image={urllib.parse.quote(url, safe='')}"
            models = ["prunaai/p-image-edit", "black-forest-labs/flux.2-klein-4b", "google/gemini-nano-banana-3"]

        for m in models:
            try:
                r = requests.get(
                    f"https://gen.pollinations.ai/image/{enc}?model={urllib.parse.quote(m, safe='')}{img_param}&nologo=true",
                    headers={"Authorization": f"Bearer {p_key}"},
                    timeout=90,
                )
                if r.ok and r.content:
                    out_file = MEDIA_DIR / f"ai_image_{int(time.time())}.png"
                    out_file.write_bytes(r.content)
                    msg = f"🎨 Pollinations AI দিয়ে ছবি তৈরি হয়েছে: {prompt}"
                    self.after(0, lambda f=out_file, m_txt=msg: self._add_bubble("assistant", m_txt, image_path=f))
                    self.speak("ছবি তৈরি হয়ে গেছে।")
                    return
            except Exception:
                pass
        self.after(0, lambda: self._add_bubble("assistant", "⚠ ছবি তৈরি করা যায়নি।"))

    def _run_pollinations_video(self, prompt: str, src_img: Path | None) -> None:
        p_key = self.cfg.get("pollinations_key", "").strip()
        if not p_key:
            self.after(0, lambda: self._add_bubble("assistant", "⚠ ভিডিও বানাতে সেটিংস থেকে Pollinations API Key যোগ করুন।"))
            return
        eng = translate_prompt_to_english(self.cfg, prompt, is_edit=False)
        enc = urllib.parse.quote(eng, safe="")
        img_param = ""
        if src_img is not None:
            url = self._upload_pollinations(p_key, src_img)
            if url:
                img_param = f"&image={urllib.parse.quote(url, safe='')}"

        models = ["bytedance/seedance-1-pro-fast", "google/veo-3.1-fast", "bytedance/seedance-2.0-fast", "alibaba/wan-3.0"]
        saw_402 = False
        last_err = "ভিডিও তৈরি করা যায়নি।"
        for m in models:
            try:
                r = requests.get(
                    f"https://gen.pollinations.ai/video/{enc}?model={urllib.parse.quote(m, safe='')}{img_param}&nologo=true",
                    headers={"Authorization": f"Bearer {p_key}"},
                    timeout=180,
                )
                if r.status_code == 402:
                    saw_402 = True
                    continue
                if r.ok and r.content:
                    out_file = MEDIA_DIR / f"ai_video_{int(time.time())}.mp4"
                    out_file.write_bytes(r.content)
                    msg = f"🎬 Pollinations AI দিয়ে ভিডিও তৈরি হয়েছে: {prompt}"
                    self.after(0, lambda f=out_file, m_txt=msg: self._add_bubble("assistant", m_txt, video_path=f))
                    self.speak("ভিডিও তৈরি হয়ে গেছে।")
                    return
                last_err = f"HTTP {r.status_code}: {r.text[:120]}"
            except Exception as e:
                last_err = str(e)
        if saw_402:
            last_err = "আপনার Pollinations API Key-তে Paid balance চালু নেই। enter.pollinations.ai থেকে Paid balance অনুমতি দিন।"
        self.after(0, lambda e=last_err: self._add_bubble("assistant", f"⚠ {e}"))

    def _open_settings(self) -> None:
        self._show_key_dialog("সেটিংস — API কোড", is_onboarding=False)

    def _show_onboarding(self) -> None:
        self._show_key_dialog("স্বাগতম! API কোড সেট করুন", is_onboarding=True)

    def _show_key_dialog(self, title: str, is_onboarding: bool) -> None:
        win = tk.Toplevel(self)
        win.title(title)
        win.geometry("460x430")
        win.configure(bg="#1E1F20")
        win.transient(self)
        win.grab_set()

        tk.Label(win, text=title, bg="#1E1F20", fg="#E3E3E3", font=("Segoe UI", 14, "bold")).pack(anchor="w", padx=20, pady=(18, 4))
        tk.Label(
            win,
            text="কথা বলা ও প্রশ্নের জন্য Gemini/Cloudflare এবং ছবি ও ভিডিওর জন্য Pollinations API Key দিন।",
            bg="#1E1F20",
            fg="#C4C7C5",
            font=("Segoe UI", 9),
            wraplength=410,
            justify="left",
        ).pack(anchor="w", padx=20, pady=(0, 12))

        def make_field(label: str, initial: str) -> tk.Entry:
            tk.Label(win, text=label, bg="#1E1F20", fg="#A8C7FA", font=("Segoe UI", 9)).pack(anchor="w", padx=20)
            e = tk.Entry(win, bg="#2B2C2E", fg="#E3E3E3", insertbackground="#E3E3E3", relief="flat", font=("Segoe UI", 10))
            e.insert(0, initial)
            e.pack(fill="x", padx=20, pady=(2, 8), ipady=5)
            return e

        e_gem = make_field("Gemini API Key (কথা বলা ও প্রশ্নের জন্য)", self.cfg.get("gemini_key", ""))
        e_cft = make_field("Cloudflare API Token (ঐচ্ছিক)", self.cfg.get("cf_token", ""))
        e_cfa = make_field("Cloudflare Account ID (ঐচ্ছিক)", self.cfg.get("cf_account", ""))
        e_pol = make_field("Pollinations API Key (ছবি ও ভিডিওর জন্য)", self.cfg.get("pollinations_key", ""))

        def on_save() -> None:
            self.cfg["gemini_key"] = e_gem.get().strip()
            self.cfg["cf_token"] = e_cft.get().strip()
            self.cfg["cf_account"] = e_cfa.get().strip()
            self.cfg["pollinations_key"] = e_pol.get().strip()
            self.cfg["onboarding_done"] = True
            save_cfg(self.cfg)
            win.destroy()

        tk.Button(
            win,
            text="সংরক্ষণ ও শুরু করুন",
            bg="#A8C7FA",
            fg="#062E6F",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            pady=7,
            command=on_save,
        ).pack(fill="x", padx=20, pady=(10, 8))

        if is_onboarding:
            skip_row = tk.Frame(win, bg="#1E1F20")
            skip_row.pack(pady=4)

            def on_skip() -> None:
                self.cfg["onboarding_done"] = True
                save_cfg(self.cfg)
                win.destroy()

            tk.Button(
                skip_row,
                text="স্কিপ",
                bg="#2B2C2E",
                fg="#A8C7FA",
                relief="flat",
                font=("Segoe UI", 10),
                padx=18,
                pady=4,
                command=on_skip,
            ).pack(side="left")
            tk.Label(skip_row, text="  অফলাইন", bg="#1E1F20", fg="#777777", font=("Segoe UI", 8)).pack(side="left")


if __name__ == "__main__":
    if os.name == "nt":
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass
    app = ItachiApp()
    app.mainloop()