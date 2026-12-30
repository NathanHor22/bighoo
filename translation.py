"""Local text translation. No audio, recording, or cloud fallback."""
import csv
import http.client
import json
from pathlib import Path
import secrets
import socket
import subprocess
import time
import unicodedata


ROOT = Path(__file__).resolve().parent
RUNTIME = ROOT / ".runtime"


def normalize(text):
    # Case, apostrophes, punctuation, * and accents can distinguish meanings.
    return " ".join(unicodedata.normalize("NFC", text).split())


class PhraseBank:
    def __init__(self, path=RUNTIME / "rhg.tsv"):
        self.index = {}
        with path.open(encoding="utf-8-sig", newline="") as stream:
            for line, pair in enumerate(csv.DictReader(stream, delimiter="\t"), 2):
                source, target = normalize(pair["rhg"]), normalize(pair["eng"])
                if source and target:
                    self.index.setdefault(source, {}).setdefault(target, line)

    def match(self, text):
        found = self.index.get(normalize(text), {})
        if len(found) != 1:
            return None
        return next(iter(found.items()))


class LocalMT:
    """Local, ephemeral, token-protected llama.cpp worker. No browser or remote calls."""
    def __init__(self, *, server=RUNTIME / "bin" / "llama-server.exe",
                 model=RUNTIME / "hy.gguf", extra_args=()):
        self.process = None
        self.token = secrets.token_urlsafe(32)
        self.server = server
        self.model = model
        self.extra_args = extra_args

    def _request(self, route, body=None, timeout=45):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=timeout)
        try:
            headers = {"Authorization": "Bearer " + self.token, "Content-Type": "application/json"}
            conn.request("GET" if body is None else "POST", route,
                         None if body is None else json.dumps(body).encode(), headers)
            res = conn.getresponse()
            data = json.loads(res.read())
            if res.status != 200:
                raise RuntimeError(f"Local engine returned {res.status}")
            return data
        finally:
            conn.close()

    def start(self):
        if self.process and self.process.poll() is None:
            return
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            self.port = sock.getsockname()[1]
        command = [
            str(self.server), "-m", str(self.model),
            "--host", "127.0.0.1", "--port", str(self.port), "--api-key", self.token,
            "--offline", "--no-webui", "--no-slots", "--no-agent", "--jinja",
            "--no-warmup", "-t", "5", "-np", "1", "-c", "2048", *self.extra_args,
        ]
        self.process = subprocess.Popen(command, cwd=RUNTIME, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL,
            creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
        until = time.monotonic() + 75
        while time.monotonic() < until:
            if self.process is None or self.process.poll() is not None:
                raise RuntimeError("The local translator stopped during startup.")
            try:
                if self._request("/health", timeout=1).get("status") == "ok":
                    return
            except (OSError, RuntimeError, http.client.HTTPException):
                pass
            time.sleep(.15)
        self.close()
        raise TimeoutError("Local model did not start.")

    def generate(self, prompt):
        self.start()
        data = self._request("/v1/chat/completions", {
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0, "max_tokens": 128, "seed": 42, "stream": False,
        })
        choice = data["choices"][0]
        if choice["finish_reason"] != "stop":
            raise RuntimeError("Incomplete output withheld.")
        result = choice["message"]["content"].strip()
        if not result:
            raise RuntimeError("Empty translation.")
        return result

    def translate(self, text, language):
        if language not in ("English", "Malay"):
            raise ValueError("Unsupported output language.")
        return self.generate(f"Translate the following text into {language}. "
            "Note that you should only output the translated result without any additional explanation:\n" + text)

    def close(self):
        process, self.process = self.process, None
        if process and process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=4)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, *_):
        self.close()


def interpret(source, text, bank, engine, want_malay=True):
    """No fuzzy substitution. English is always displayed as the intermediate text."""
    text = normalize(text)
    if not text or len(text) > 360 or "<｜" in text or "<|" in text:
        raise ValueError("Enter one short sentence, up to 360 characters.")
    result = {"english": "", "malay": "", "line": None, "warning": ""}
    if source == "Rohingya":
        exact = bank.match(text)
        if not exact:
            result["warning"] = "No unique exact match. Ask a qualified interpreter."
            return result
        english, result["line"] = exact
    elif source == "Bangla":
        if not any("\u0980" <= c <= "\u09ff" for c in text):
            raise ValueError("Enter Bangla in Bengali script, or change the input language.")
        english = engine.translate(text, "English")
        if normalize(english) == text:
            result["warning"] = "The model repeated the input. Translation withheld."
            return result
        warnings = []
        if set(text.strip("।!?.,").split()) & {"ওকে", "তাকে", "তার", "সে", "তিনি", "তাঁর"}:
            warnings.append("Check pronouns. English may add gender.")
        if "ভাই" in text or "বোন" in text:
            warnings.append("Check kinship. Malay may add age or seniority.")
        if "দোভাষী" in text:
            warnings.append("Check the distinction between an interpreter and a translator.")
        result["warning"] = " ".join(warnings)
    elif source == "English":
        english = text
    else:
        raise ValueError("Choose a source language.")
    result["english"] = english
    if want_malay:
        result["malay"] = engine.translate(english, "Malay")
    return result
