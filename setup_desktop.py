"""Restore the pinned Windows CPU inference runtime and bilingual phrase bank."""
import hashlib
from pathlib import Path
import shutil
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parent / ".runtime"
MODEL = "https://huggingface.co/tencent/Hy-MT2-1.8B-GGUF/resolve/6c541cd9ceb0f6ae60efb2c29fb597a498203db1/"
DATA = "https://huggingface.co/datasets/CLEAR-Global/Gamayun-kits/resolve/b80906d9440a93b70bb1d4f5b8cf7f9bfea2c8da/"
BUILD = "https://github.com/ggml-org/llama.cpp/releases/download/b13813/llama-b13813-bin-win-cpu-x64.zip"


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def fetch(url, name, expected=None):
    dest = ROOT / name
    if dest.is_file() and (expected is None or digest(dest) == expected):
        return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    partial = dest.with_suffix(dest.suffix + ".partial")
    with urllib.request.urlopen(url, timeout=180) as response, partial.open("wb") as out:
        shutil.copyfileobj(response, out)
    if expected and digest(partial) != expected:
        raise ValueError(f"Download failed integrity check for {name}")
    partial.replace(dest)
    return dest


if __name__ == "__main__":
    ROOT.mkdir(exist_ok=True)
    fetch(MODEL+"Hy-MT2-1.8B-Q4_K_M.gguf","hy.gguf","dc5f44fcf1fa496ee7ad725982c0c8c553a4de00259b53af84c4b89fb0c06699")
    fetch(DATA+"parallel/rhg-eng/kit5k.tsv","rhg.tsv","eb42307d6908efc0983231b9ff3f52c41a04722b5f87c6fe0d28a6df789da70a")
    if not (ROOT / "bin" / "llama-server.exe").is_file():
        archive = fetch(BUILD, "engine.zip", "8de45d14a523988996d0558b33aa59746df8174e3034f913c37608de28fd9cc1")
        with zipfile.ZipFile(archive) as z:
            z.extractall(ROOT / "bin")
    fetch(MODEL+"LICENSE.txt", "LICENSE-HY.txt")
    fetch("https://raw.githubusercontent.com/ggml-org/llama.cpp/b13813/LICENSE","bin/LICENSE-llama.cpp.txt")
    print("Desktop assets ready.")
