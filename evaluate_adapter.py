"""Score held-out text and replay ASR without passing captions to either model."""
import argparse
import hashlib
import json
from pathlib import Path
from time import perf_counter

from evaluate_rhg import metrics
from paired_rhg import paired_check
from rhg_adapter import DEST, WEIGHT_HASH, decode, open_adapter, restore
from rhg_audit import make_spelling, training_ids
from rhg_data import RESULTS, load
from trial_translategemma import MMS_HASH, MMS, checked

OUT = RESULTS / "adapter"


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def replay(spelling, rows):
    return [dict(window=i, start=row["start"], end=row["end"], mms=row["mms"],
                 candidate=spelling.convert(row["mms"])[0])
            for i, row in enumerate(rows, 1)]


def run(adapter, directory, new_audio=None):
    data, split = load()
    report = read(adapter / "report.json")
    config, history = report["config"], report["history"]
    if (len(history) != config["epochs"] or config["weight_hash"] != WEIGHT_HASH or
            config["training_rows"] != training_ids(data, split) or
            not set(config["dev_rows"]) <= set(split["dev"]) or
            report["best_epoch"] != max(history, key=lambda x:x["dev_chrf"])["epoch"]):
        raise ValueError("Incomplete or incompatible training run")
    best = adapter / f"epoch-{report['best_epoch']}.safetensors"
    spelling = make_spelling(data, split)
    checked(MMS, MMS_HASH)
    directory.mkdir(parents=True, exist_ok=True)

    def save(name, value):
        tmp = directory / (name + ".tmp")
        tmp.write_bytes((json.dumps(value, ensure_ascii=False, indent=2)+"\n").encode())
        tmp.replace(directory / (name + ".json"))

    def translate_video(rows):
        for key, target in [("mms", "raw_en"), ("candidate", "spelling_en")]:
            texts = [r[key] for r in rows]
            outputs = decode(tok, model, texts, beams=4, size=8)
            for row, english in zip(rows, outputs, strict=True):
                row[target] = english
        return rows

    if new_audio is not None:
        if (directory / "extra.json").exists():
            raise FileExistsError("Choose a new directory for extra footage")
        tok, model = open_adapter()
        restore(model, best)
        rows = replay(spelling, read(new_audio)["segments"])
        save("extra", translate_video(rows))
        print(f"Translated {len(rows)} new windows", flush=True)
        return
    if (directory / "metrics.json").exists():
        raise FileExistsError("Choose a fresh --out directory")
    rows = [{"row":i, "source":data[i][0], "reference":data[i][1]} for i in split["test"]]
    video = replay(spelling, read(MMS))
    baseline = read(RESULTS / "dictionary/test.json")
    for case, old in zip(rows, baseline, strict=True):
        if any(case[k] != old[k] for k in case):
            raise ValueError("Reference mismatch")
    save("training", report)
    result = dict(beam_width=4, max_new_tokens=72, mms_sha256=MMS_HASH,
                  adapter_sha256=hashlib.sha256(best.read_bytes()).hexdigest(),
                  best_epoch=report["best_epoch"], video_windows=len(video))
    tok, model = open_adapter()
    restore(model, best)
    start = perf_counter()
    save("video", translate_video(video))
    print("Video replay complete", round(perf_counter()-start, 1), "s", flush=True)
    for row, prior in zip(rows, baseline, strict=True):
        row["original"] = prior["tuned"]
    for i in range(0, len(rows), 100):
        subset = rows[i:i+100]
        outputs = decode(tok, model, [r["source"] for r in subset], beams=4, size=12)
        for row, pred in zip(subset, outputs, strict=True):
            row["tuned"] = pred
        print("Held-out pairs", i+len(subset), flush=True)
    save("test", rows)
    for key in ("original", "tuned"):
        result[key] = metrics([r[key] for r in rows], [r["reference"] for r in rows])
    result["paired_vs_dictionary"] = paired_check(rows)
    result["changed_video_outputs"] = sum(r["raw_en"] != r["spelling_en"] for r in video)
    save("metrics", result)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--adapter", type=Path, default=DEST)
    parser.add_argument("--out", type=Path, default=OUT)
    parser.add_argument("--extra", type=Path, help="Replay another local ASR manifest only")
    args = parser.parse_args()
    run(args.adapter, args.out, args.extra)
