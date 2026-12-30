"""Offline evaluation of the Bengal Creative Media Rohingya test video.

Run each recognizer on the same audio windows. This code never reads video
frames, caption files or translations while recognizing speech.
"""
import argparse
import hashlib
import itertools
import json
import os
from pathlib import Path
import re
import time
import unicodedata

os.environ["HF_HUB_OFFLINE"] = "1"
import av
import numpy as np
import onnxruntime as ort

from translation import LocalMT, PhraseBank

RATE = 16_000
VIDEO = "bengal-creative-media.webm"
VIDEO_HASH = "fd2ebfc180e420f9d1f07327f245544b8e7cd208b80d10bd0c5ff57a960fe407"


def audio(path, expected=VIDEO_HASH):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != expected:
            raise ValueError("Unexpected evaluation video")
    with av.open(path) as media:
        resampler = av.AudioResampler(format="fltp", layout="mono", rate=RATE)
        pieces = [y.to_ndarray()[0] for x in media.decode(audio=0)
                  for y in resampler.resample(x)]
        pieces.extend(y.to_ndarray()[0] for y in resampler.resample(None))
    return np.concatenate(pieces)


def session(path):
    opts = ort.SessionOptions()
    opts.intra_op_num_threads = 5
    return ort.InferenceSession(str(path), opts, providers=["CPUExecutionProvider"])


def regions(samples, path):
    # Silero VAD, 32 ms frames, 64 samples of context. Join short pauses.
    vad = session(path)
    state = np.zeros((2, 1, 128), np.float32)
    signal = np.pad(samples, (64, 512))
    spans = []
    for i in range(0, len(samples), 512):
        p, state = vad.run(None, dict(input=signal[None, i:i+576], state=state,
                                     sr=np.array(RATE, dtype=np.int64)))
        if p.item() < 0.5:
            continue
        if spans and i - spans[-1][1] < 13 * 512:
            spans[-1][1] = i + 512
        else:
            spans.append([i, i + 512])
    pad = int(0.16 * RATE)
    return [(max(0, a-pad), min(len(samples), b+pad)) for a, b in spans
            if b - a >= 0.25 * RATE]


def onnx_variants(lab, clips, stage):
    model = session(lab / ("asr.onnx" if stage == "omni" else "lid.onnx"))
    if stage == "omni":
        labels = {int(i): t for t, i in (s.rsplit(" ", 1) for s in
                  (lab / "tokens.txt").read_text(encoding="utf8").splitlines())}
    else:
        labels = json.loads((lab / "lid.json").read_text(encoding="utf8"))["id2label"]
    def predict(x):
        norm = (x - x.mean()) / np.sqrt(x.var() + 1e-7)
        outputs = model.run(None, {model.get_inputs()[0].name: norm[None, :]})[0][0]
        if stage == "lid":
            return [labels[str(i)] for i in outputs.argsort()[::-1][:3]]
        return "".join(labels[i] for i, _ in itertools.groupby(outputs.argmax(-1))
                       if i >= 4).strip()
    predict(clips[0])
    for x in clips:
        start = time.perf_counter()
        text = predict(x)
        yield text, round((time.perf_counter() - start) * 1000, 1)


def mms(lab, clips, compact=False):
    import torch
    from safetensors.torch import load_file
    from transformers import AutoProcessor, Wav2Vec2ForCTC
    path = lab / "mms"
    device = "cuda" if torch.cuda.is_available() else "cpu"
    print("Inference on", torch.cuda.get_device_name(0) if device == "cuda" else device)
    proc = AutoProcessor.from_pretrained(path, target_lang="rhg", local_files_only=True)
    dtype = torch.bfloat16 if compact and device == "cuda" else torch.float32
    model = Wav2Vec2ForCTC.from_pretrained(path, local_files_only=True, dtype=dtype)
    model.load_adapter("rhg", local_files_only=True)
    adapter = load_file(path / "adapter.rhg.safetensors")
    weights = model.state_dict()
    assert adapter and all(torch.equal(t.to(weights[k].dtype), weights[k]) for k, t in adapter.items())
    assert proc.tokenizer.target_lang == "rhg" and model.lm_head.out_features == 38
    model.to(device=device, dtype=dtype).eval()

    @torch.inference_mode()
    def predict(clip):
        features = proc(clip, sampling_rate=RATE, return_tensors="pt")
        features = {k:v.to(device, dtype=dtype if v.is_floating_point() else v.dtype)
                    for k, v in features.items()}
        scores = model(**features).logits[0]
        ids = scores.argmax(-1).cpu().tolist()
        return proc.decode(ids, skip_special_tokens=True)

    predict(clips[0])
    for x in clips:
        start = time.perf_counter()
        text = predict(x)
        yield text, round((time.perf_counter() - start) * 1000, 1)


def translate(lab, data, key):
    # Experimental Rohingya -> English path. Never used by desktop.py.
    import torch
    from transformers import MarianTokenizer, MarianMTModel
    modeldir = lab / "base"
    tok = MarianTokenizer.from_pretrained(modeldir, local_files_only=True)
    model = MarianMTModel.from_pretrained(modeldir, local_files_only=True)
    model.to("cuda" if torch.cuda.is_available() else "cpu").eval()
    texts = [row[key] for row in data]
    results = []
    with torch.inference_mode():
        for i in range(0, len(texts), 8):
            batch = texts[i:i+8]
            inputs = tok(batch, padding=True, return_tensors="pt").to(model.device)
            ids = model.generate(**inputs, num_beams=4, max_new_tokens=96, do_sample=False)
            results.extend(tok.batch_decode(ids, skip_special_tokens=True))
    return [v if source else "" for v, source in zip(results, texts)]


def tokens(text):
    return re.findall("[a-z]+", unicodedata.normalize("NFKD", text.casefold())
                      .encode("ascii", "ignore").decode("ascii"))


def try_hy(lab, data):
    # No subtitles, scene descriptions or reference meanings in the prompts.
    gloss = {}
    for line in (lab / "lexicon.jsonl").read_text(encoding="utf8").splitlines():
        term = json.loads(line)
        parts = tokens(term["rohingyalish"])
        if len(parts) == 1 and len(parts[0]) >= 3:
            gloss.setdefault(parts[0], set()).add(term["english"])
    with LocalMT() as engine:
        for row in data:
            text = row["mms"]
            hints = {}
            for word in tokens(text):
                # Experimental only. A shared root doesn't establish meaning.
                for n in range(len(word), max(3, len(word) - 6) - 1, -1):
                    key = word[:n]
                    if key in gloss and len(gloss[key]) <= 4:
                        hints[key] = sorted(gloss[key])
                        break
            row["hints"] = hints
            row["direct_en"] = engine.translate(text, "English")
            terms = "\n".join(f"{k} translates to {' or '.join(v)}" for k, v in hints.items())
            prompt = ("Reference the following translations:\n" + terms +
                      "\nTranslate the following text into English. Note that you must ONLY output "
                      "the translated result without any additional explanation:\n" + text)
            row["guided_en"] = engine.generate(prompt) if hints else row["direct_en"]
            print(row["start"], row["direct_en"], "|", row["guided_en"])


def main():
    p = argparse.ArgumentParser()
    p.add_argument("stage", choices=["mms", "lid", "lid15", "omni", "translate", "hy"])
    p.add_argument("--lab", type=Path, default=Path("D:/bighoo-lab"))
    p.add_argument("--out", type=Path, default=Path("video-results"))
    args = p.parse_args()
    args.out.mkdir(exist_ok=True, parents=True)
    if args.stage == "hy":
        data = json.loads((args.out / "mms.json").read_text(encoding="utf8"))
        try_hy(args.lab, data)
    elif args.stage == "translate":
        data = json.loads((args.out / "mms.json").read_text(encoding="utf8"))
        for row, en in zip(data, translate(args.lab, data, "mms"), strict=True):
            row["draft_en"] = en
            print(row["start"], en)
    else:
        raw = audio(args.lab / VIDEO)
        if args.stage == "lid15":
            size = RATE * 15
            spans = [(i, min(i + size, len(raw))) for i in range(0, len(raw), size)]
        else:
            spans = regions(raw, args.lab / "vad.onnx")
        clips = [raw[a:b] for a, b in spans]
        bank = PhraseBank()
        print("Full duration", len(raw)/RATE, "windows", len(clips),
              "duration with padding", sum(map(len, clips))/RATE)
        predictions = (mms(args.lab, clips) if args.stage == "mms" else
                       onnx_variants(args.lab, clips, args.stage))
        data = []
        for (a, b), (text, ms) in zip(spans, predictions, strict=True):
            row = dict(start=a/RATE, end=b/RATE, inference_ms=ms)
            row["lid" if args.stage == "lid15" else args.stage] = text
            if args.stage in ("omni", "mms"):
                row["exact_match"] = bank.match(text)
            print(row["start"], row["end"], text)
            data.append(row)
    (args.out / (args.stage + ".json")).write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf8")


if __name__ == "__main__":
    main()
