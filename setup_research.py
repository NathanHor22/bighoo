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
MMS = "https://huggingface.co/facebook/mms-1b-all/resolve/3d33597edbdaaba14a8e858e2c8caa76e3cec0cd/"
SPEECH = {
    "adapter.rhg.safetensors": "4a1909102d4c1c988a59174e587956444e1c154fc684d656ac81ef9068b5b57c",
    "config.json": "ee172ef39a0e40c55403fb811fa0f56c6198c7ed21a2bdf5bd0e72e52c07a41c",
    "preprocessor_config.json": "f724fdad65341e79bd9741888fe4e8ce1bb2e7b44fc8216c28c591afb1e202f4",
    "README.md": "3c0f40d0b0087814e046376117fda9b1b10cc6fc395301a96218a6f954dde359",
    "special_tokens_map.json": "9046da57c270c8e74d0f38832b4adce269c9d914ef21d2a0925e7772152dd793",
    "tokenizer_config.json": "42a65547cf0654d12263ece7c909c4b0c574b660c78658f806c772cc223bc01b",
    "vocab.json": "0375a07a977a599040a7ff333b6974996965cd93754020619518c15db7691f01",
    "model.safetensors": "0f1d95ce43d27e03d5d8dd56c697c805460f967c793dd2cbec2e8e8012deda98",
}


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
    if mode == "speech":
        from review_audio import CLIPS
        from video_trial import VIDEO, VIDEO_HASH
        flu = ("https://upload.wikimedia.org/wikipedia/commons/0/01/Tandil_beyaram_fuk_ki%EF%BC%9F_-_"
               "Hygiene_Education_Against_the_Flu_%28Rohingya_w._English_Subtitles%29.webm")
        ensure(LAB / VIDEO, [flu], VIDEO_HASH)
        for meta in CLIPS.values():
            ensure(LAB / meta["file"], [meta["url"]], meta["sha256"])
        vad = ("https://huggingface.co/onnx-community/silero-vad/resolve/"
               "e71cae966052b992a7eca6b17738916ce0eca4ec/onnx/model.onnx")
        ensure(LAB / "vad.onnx", [vad], "a4a068cd6cf1ea8355b84327595838ca748ec29a25bc91fc82e6c299ccdc5808")
        for file, sha in SPEECH.items():
            ensure(LAB / "mms" / file, [MMS + file], sha)
        return
    ensure(RUNTIME / "rhg.tsv", [DATA + "parallel/rhg-eng/kit5k.tsv"], DATA_HASH)
    if mode == "text":
        return
    ensure(LAB / "lexicon.jsonl", [LEX + f"train-{i:05d}-of-00004.jsonl" for i in range(4)], LEX_SHA)
    for file, sha in FILES.items():
        ensure(LAB / "m2m100_418M" / file, [M2M + file], sha)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["text", "train", "speech"])
    setup(parser.parse_args().mode)
    print("Verified local experiment files.")
