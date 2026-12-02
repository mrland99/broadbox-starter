"""Notifications for mission control: the laptop's voice, Slack, and macOS desktop alerts.

Patterns follow Talha's mcp-terra notify code: the Slack webhook is read once at start from the environment (or the
git-ignored mission-control/.env), must be an https://hooks.slack.com/ address, is never printed, and every message
is checked for secret-looking text before it is sent. osascript and `say` get the text as arguments or on standard
input, never pasted into a script, so a message cannot run commands. Nothing here blocks the web server: each
channel runs in its own background queue.
"""

from __future__ import annotations

import json
import os
import queue
import re
import shutil
import subprocess
import sys
import threading
import time
import urllib.request
import uuid
from pathlib import Path
from urllib.parse import urlparse

HERE = Path(__file__).resolve().parent
ENV_KEYS = ("SLACK_WEBHOOK_URL", "SLACK_BOT_TOKEN", "SLACK_CHANNEL", "MC_VOICE")
_SECRET = re.compile(r"(xox[abposr]-[A-Za-z0-9-]{8,}|hooks\.slack\.com/services/\S+|AKIA[0-9A-Z]{16}|ghp_[A-Za-z0-9]{20,}"
                     r"|github_pat_[A-Za-z0-9_]{20,}|sk-[A-Za-z0-9_-]{20,}|-----BEGIN [A-Z ]*PRIVATE KEY-----"
                     r"|AIza[0-9A-Za-z_-]{30,})")


def load_env(path: Path = HERE / ".env") -> dict:
    """KEY=VALUE lines from the git-ignored .env file, for the known keys only; real environment variables win."""
    found = {}
    try:
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            k, v = line.split("=", 1)
            k = k.strip().removeprefix("export ").strip()
            if k in ENV_KEYS:
                found[k] = v.strip().strip('"').strip("'")
    except OSError:
        pass
    return {k: os.environ.get(k, "").strip() or found.get(k, "") for k in ENV_KEYS}


def _clean(s: str, n: int) -> str:
    return "".join(ch for ch in (s or "") if ch == " " or (0x20 <= ord(ch) and ord(ch) != 0x7F))[:n]


class Notifier:
    def __init__(self, log, desktop=True, voice=None):
        self.log = log                            # callable(str): the app's log line
        env = load_env()
        self._webhook = env["SLACK_WEBHOOK_URL"]
        self._bot, self._channel = env["SLACK_BOT_TOKEN"], env["SLACK_CHANNEL"]
        self.voice = voice or env["MC_VOICE"] or ""
        self.muted = False
        self.laptop_voice = sys.platform == "darwin" and shutil.which("say") is not None
        self.desktop = desktop and sys.platform == "darwin" and shutil.which("osascript") is not None
        if self._webhook:
            u = urlparse(self._webhook)
            if u.scheme != "https" or (u.hostname or "").lower() != "hooks.slack.com":
                self.log("Slack: SLACK_WEBHOOK_URL is not an https://hooks.slack.com/ address, so Slack is off.")
                self._webhook = ""
        self.log("Slack: webhook set, messages will be posted." if self._webhook else
                 "Slack: SLACK_WEBHOOK_URL is not set, so Slack messages are skipped (the app works without it).")
        if self._bot and self._channel:
            self.log("Slack: bot token and channel set, GIFs can be uploaded.")
        self.log("Voice: the laptop speaks with macOS say." if self.laptop_voice else
                 "Voice: macOS say is not available; use the browser voice toggle.")
        self._say_q: queue.Queue = queue.Queue(maxsize=30)
        self._net_q: queue.Queue = queue.Queue(maxsize=200)
        threading.Thread(target=self._say_loop, daemon=True).start()
        threading.Thread(target=self._net_loop, daemon=True).start()
        self._say_proc = None

    # -- status -------------------------------------------------------------------------------------------------
    def status(self) -> dict:
        return {"slack": bool(self._webhook), "slack_upload": bool(self._bot and self._channel),
                "laptop_voice": self.laptop_voice, "desktop": self.desktop, "muted": self.muted}

    # -- public entry points ------------------------------------------------------------------------------------
    def speak(self, text: str):
        if self.muted or not self.laptop_voice or not self.speak_on_laptop:
            return
        try:
            self._say_q.put_nowait(_clean(text, 400))
        except queue.Full:
            pass

    speak_on_laptop = True

    def slack(self, text: str):
        if self._webhook:
            try:
                self._net_q.put_nowait(("slack", _clean(text, 3000)))
            except queue.Full:
                pass

    def desktop_alert(self, title: str, text: str):
        if self.desktop and not self.muted:
            try:
                self._net_q.put_nowait(("desktop", (_clean(title, 120), _clean(text, 400))))
            except queue.Full:
                pass

    def upload(self, data: bytes, filename: str, comment: str):
        if self._bot and self._channel:
            self._net_q.put(("upload", (data, filename, _clean(comment, 1000))))
            return True
        return False

    def stop_speaking(self):
        p = self._say_proc
        if p and p.poll() is None:
            p.terminate()
        while not self._say_q.empty():
            try:
                self._say_q.get_nowait()
            except queue.Empty:
                break

    # -- workers ------------------------------------------------------------------------------------------------
    def _say_loop(self):
        say = shutil.which("say")
        while True:
            text = self._say_q.get()
            if self.muted or not say:
                continue
            args = [say] + (["-v", self.voice] if self.voice else [])
            try:
                # The text goes on standard input, never on a command line a shell could read.
                self._say_proc = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                                                  stderr=subprocess.DEVNULL)
                self._say_proc.communicate(text.encode("utf-8"), timeout=60)
            except Exception as exc:          # noqa: BLE001  a failed voice must never stop the app
                self.log(f"Voice: say failed ({type(exc).__name__}).")

    def _net_loop(self):
        while True:
            kind, payload = self._net_q.get()
            try:
                if kind == "slack":
                    self._post_slack(payload)
                elif kind == "desktop":
                    self._post_desktop(*payload)
                elif kind == "upload":
                    self._upload(*payload)
            except Exception as exc:          # noqa: BLE001
                self.log(f"{kind}: failed ({type(exc).__name__}: {str(exc)[:160]})")
            time.sleep(0.3)

    def _post_slack(self, text: str):
        body = json.dumps({"text": text}).encode("utf-8")
        if _SECRET.search(text):
            self.log("Slack: message refused because it looked like it held a secret.")
            return
        req = urllib.request.Request(self._webhook, data=body, headers={"Content-Type": "application/json"})
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        with opener.open(req, timeout=10) as r:
            ok = r.status == 200
        self.log("Slack: posted." if ok else f"Slack: refused with HTTP {r.status}.")

    def _post_desktop(self, title: str, text: str):
        script = 'on run {t, m}\n display notification m with title t\nend run'
        subprocess.run([shutil.which("osascript"), "-e", script, title, text], capture_output=True, timeout=10,
                       check=False)

    def _upload(self, data: bytes, filename: str, comment: str):
        """Slack's three-step external upload with a bot token (files:write scope). Not tested on a real
        workspace yet."""
        if _SECRET.search(comment):
            self.log("Slack upload: refused, the comment looked like it held a secret.")
            return
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        auth = {"Authorization": f"Bearer {self._bot}"}

        def api(method, form=None, js=None):
            if js is not None:
                req = urllib.request.Request(f"https://slack.com/api/{method}", data=json.dumps(js).encode(),
                                             headers={**auth, "Content-Type": "application/json; charset=utf-8"})
            else:
                from urllib.parse import urlencode
                req = urllib.request.Request(f"https://slack.com/api/{method}", data=urlencode(form).encode(),
                                             headers={**auth, "Content-Type": "application/x-www-form-urlencoded"})
            with opener.open(req, timeout=60) as r:
                return json.loads(r.read().decode())
        j1 = api("files.getUploadURLExternal", form={"filename": filename, "length": str(len(data))})
        if not j1.get("ok"):
            self.log(f"Slack upload: {j1.get('error', 'failed')}.")
            return
        boundary = uuid.uuid4().hex
        body = (f"--{boundary}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{filename}\"\r\n"
                f"Content-Type: application/octet-stream\r\n\r\n").encode() + data + f"\r\n--{boundary}--\r\n".encode()
        req = urllib.request.Request(j1["upload_url"], data=body,
                                     headers={"Content-Type": f"multipart/form-data; boundary={boundary}"})
        with opener.open(req, timeout=120) as r:
            if r.status != 200:
                self.log(f"Slack upload: file bytes refused (HTTP {r.status}).")
                return
        targets = [t for t in self._channel.replace(",", " ").split() if t]
        for t in targets:
            j3 = api("files.completeUploadExternal",
                     js={"files": [{"id": j1["file_id"], "title": filename}], "channel_id": t,
                         "initial_comment": comment})
            self.log("Slack upload: GIF posted." if j3.get("ok") else f"Slack upload: {j3.get('error', 'failed')}.")
