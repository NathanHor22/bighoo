"""Download and validate experiment inputs. Evaluation outputs and credentials stay separate."""
import argparse
from pathlib import Path
import shutil
import urllib.request

from rhg_data import DATA_HASH, RUNTIME
from rhg_lexicon import LAB, LEX_SHA
from setup_desktop import DATA, digest

M2M = "https://huggingface.co/facebook/m2m100_418M/resolve/55c2e61bbf05dfb8d7abccdc3fae6fc8512fd636/"
FILES = {
    "generation_config.json": "aed76366507333ddbb8bd49960f23c82fe6446b3319a46a54befdb45324ccf61",
    "tokenizer_config.json": "a53e6aa83da0b82565ed90c3849056307a9453843322ac5b8439ec4b9497fe48",
    "config.json": "df0ae43e4e4b0d7e3c97b7f447857a70ef6b6a2aa1f145cedbcc730d95f67134",
    "special_tokens_map.json": "c1a4f86c3874d279ae1b2a05162858db5dd6c61665d84223ed886cbcff08fda6",
    "README.md": "1fd660f130aedc5ecf1796b47ab47d43d3c4b36541f5387b7adb3df75cb5dfdb",
    "sentencepiece.bpe.model": "d8f7c76ed2a5e0822be39f0a4f95a55eb19c78f4593ce609e2edbc2aea4d380a",
    "vocab.json": "b6e77e474aeea8f441363aca7614317c06381f3eacfe10fb9856d5081d1074cc",
    "pytorch_model.bin": "d907ea45e4e4b9db163382a6674f6218b3c59566fe06d77f4055c208b4e87ed1",
}
LEX = ("https://huggingface.co/datasets/rohingyalanguage/rohingya-hanifi-rohingyalish-english/"
       "resolve/5cd3344bd0653835af3fc53ad759852aae94f058/data/")


def ensure(dest, urls, expected):
    if dest.exists():
        if digest(dest) != expected:
            raise ValueError(f"Unexpected local content, leaving {dest} unchanged")
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    from tempfile import NamedTemporaryFile
    with NamedTemporaryFile(dir=dest.parent, delete=False, suffix=".partial") as tmp:
        path = Path(tmp.name)
    try:
        with path.open("wb") as out:
            for url in urls:
                req = urllib.request.Request(url, headers={"User-Agent":
                    "BighooResearch/0.1 (https://github.com/NathanHor22/bighoo)"})
                with urllib.request.urlopen(req, timeout=120) as r:
                    shutil.copyfileobj(r, out)
        if digest(path) != expected:
            raise ValueError(f"Source digest mismatch for {dest}")
        path.rename(dest)
    finally:
        path.unlink(missing_ok=True)


def setup(mode):
    ensure(RUNTIME / "rhg.tsv", [DATA + "parallel/rhg-eng/kit5k.tsv"], DATA_HASH)
    if mode == "text":
        return
    ensure(LAB / "lexicon.jsonl", [LEX + f"train-{i:05d}-of-00004.jsonl" for i in range(4)], LEX_SHA)
    for file, sha in FILES.items():
        ensure(LAB / "m2m100_418M" / file, [M2M + file], sha)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["text", "train"])
    setup(parser.parse_args().mode)
    print("Verified local experiment files.")
