"""Offline translation-only replay of fixed MMS windows. No caption access."""
import argparse
import hashlib
import json
from pathlib import Path
import time

from rhg_data import load, RESULTS
from translation import LocalMT, ROOT

MODELS = {
    4: "81200d03e843d2ec1ece6eeafe7d13cb6e5211e1fcd336ade55790b683a08330",
    12: "b7aac4b4be7ab0c49b6556c29c4467e74313df7f1e95d9f9676bb2adf0afa528",
}
MMS = ROOT / "video-results/mms.json"
MMS_HASH = "6eeafe1c3f006dacc0782a9edcbd6a1814a32c5c7edfc0f3556c8e0bf81dc564"
OUT = RESULTS / "translategemma"
INDIC_HASH = "a61aef2d82a5c9d619fc0176148e22ea130ae08a4bd24eac805b90b810b84d67"


def checked(path, expected):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError(f"Unexpected file contents for {path}")


def sources(lab):
    from video_trial import audio, regions, VIDEO, RATE
    samples = audio(lab / VIDEO)  # verifies the original video digest
    spans = regions(samples, lab / "vad.onnx")
    checked(MMS, MMS_HASH)
    rows = json.loads(MMS.read_text(encoding="utf8"))
    previous = json.loads((RESULTS / "dictionary/mms.json").read_text(encoding="utf8"))
    if len(rows) != 35 or len(spans) != len(rows):
        raise ValueError("Unexpected segmentation")
    inputs = []
    for n, ((a, b), row, old) in enumerate(zip(spans, rows, previous, strict=True), 1):
        if (row["start"], row["end"]) != (a / RATE, b / RATE) or any(
                row[k] != old[k] for k in ("start", "end", "mms")):
            raise ValueError(f"Audio timestamps or cached recognition changed at {n}")
        inputs.append(dict(window=n, start=row["start"], end=row["end"], source=row["mms"]))
    data, split = load()
    sample = json.loads((RESULTS / "dictionary/metrics.json").read_text(encoding="utf8"))["manual_sample_rows"]
    if len(set(sample)) != 30 or not set(sample) <= set(split["test"]):
        raise ValueError("Written controls must come from the previous test sample")
    return inputs + [dict(row=i, source=data[i][0]) for i in sample]


def prompt(text, language="Rohingya (Latin script)", code="rhg-Latn"):
    # Use the GGUF text template with the Table 5 language name and code.
    # llama.cpp adds the initial BOS token. No chat history or examples.
    if not text.strip() or "<" in text:
        raise ValueError("Invalid test text")
    return (
        f"<start_of_turn>user\nYou are a professional {language} ({code}) to English (en) translator. "
        f"Your goal is to accurately convey the meaning and nuances of the original {language} "
        "text while adhering to English grammar, vocabulary, and cultural sensitivities.\n"
        "Produce only the English translation, without any additional explanations or commentary. "
        f"Please translate the following {language} text into English:\n\n\n{text.strip()}"
        "<end_of_turn>\n<start_of_turn>model\n"
    )


def predict(engine, instruction):
    start = time.perf_counter()
    response = engine._request("/completion", {
        "prompt": instruction, "temperature": 0, "seed": 42, "n_predict": 128,
        "cache_prompt": True, "stream": False, "stop": ["<end_of_turn>"],
    }, timeout=180)
    ms = round((time.perf_counter() - start) * 1000, 1)
    return dict(english=response["content"].strip(), ms=ms, stop=response["stop_type"],
                tokens=response["tokens_predicted"])


def run_indic(args, items):
    """Regional comparison using the same decoding settings as the tuned model."""
    from rhg_model import open_model, decode
    directory = args.lab / "opus-inc-en"
    checked(directory / "model.safetensors", INDIC_HASH)
    path = args.out / "indic.json"
    if path.exists():
        raise FileExistsError("Use --out to keep the previous Indic run intact.")
    tok, net = open_model(directory)
    spec = dict(model="Helsinki-NLP/opus-mt-tc-bible-big-inc-en", sha256=INDIC_HASH,
                mms_sha256=MMS_HASH, beams=4, token_limit=72, device=str(net.device))
    decode(tok, net, [items[0]["source"]])
    rows = []
    for item in items:
        begin = time.perf_counter()
        text, = decode(tok, net, [item["source"]])
        ms = round((time.perf_counter() - begin) * 1000, 1)
        rows.append(dict(**item, english=text, ms=ms))
        print(item.get("window", item.get("row")), ms, text[:180], flush=True)
    args.out.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(dict(config=spec, predictions=rows),
                                indent=2, ensure_ascii=False) + "\n", encoding="utf8")


def run(args):
    args.lab = args.lab.resolve()
    items = sources(args.lab)
    if args.size == "indic":
        return run_indic(args, items)
    size = int(args.size)
    model = args.lab / f"translategemma-{args.size}b-it.Q4_K_M.gguf"
    checked(model, MODELS[size])
    server = args.lab / "vk-b13813/llama-server.exe"
    gpu = args.gpu_layers
    options = ("-ngl", str(gpu), "-b", "256", "-ub", "128", "--no-mmproj", "--chat-template", "gemma")
    args.out.mkdir(parents=True, exist_ok=True)
    path = args.out / f"{args.size}b.json"
    spec = dict(model=model.name, sha256=MODELS[size], server=server.parent.name,
                gpu_layers=gpu, mms_sha256=MMS_HASH, template=prompt("{text}"))
    state = dict(config=spec, predictions=[])
    if path.exists():
        state = json.loads(path.read_text(encoding="utf8"))
        rows = state["predictions"]
        if state["config"] != spec or len(rows) > len(items) or any(
                any(row[k] != v for k, v in item.items()) for row, item in zip(rows, items)):
            raise ValueError("Previous run differs. Choose a fresh --out folder.")
        if len(rows) == len(items):
            print("Already complete", path)
            return
    print("Verified video, segmentation, two stored MMS runs and model digest.", flush=True)
    with LocalMT(server=server, model=model, extra_args=options) as engine:
        check = predict(engine, prompt("Où est la gare ?", "French", "fr"))
        print("Warm-up", check, flush=True)
        if "station" not in check["english"].lower():
            raise RuntimeError("Translation sanity check failed")
        state["warmup"] = check
        for item in items[len(state["predictions"]):]:
            result = predict(engine, prompt(item["source"]))
            state["predictions"].append({**item, **result})
            tmp = path.with_suffix(".tmp")
            tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf8")
            tmp.replace(path)
            print(item.get("window", item.get("row")), result["ms"], result["english"][:200], flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("size", choices=["4", "12", "indic"])
    p.add_argument("--lab", type=Path, default=Path("D:/bighoo-lab"))
    p.add_argument("--out", type=Path, default=OUT)
    p.add_argument("--gpu-layers", type=int)
    args = p.parse_args()
    if args.size != "indic" and args.gpu_layers is None:
        p.error("Choose --gpu-layers for llama.cpp.")
    run(args)
