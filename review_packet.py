"""Build a local listening task without showing model output to the reviewer."""
import argparse
import hashlib
import json
from pathlib import Path
import wave
import zipfile

from rhg_data import ROOT, RESULTS, normalize
from rhg_lexicon import LAB
from setup_desktop import digest


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


def sources():
    from video_trial import VIDEO, VIDEO_HASH
    notes = read(ROOT / "video-results/notes.json")
    yield "flu", dict(file=VIDEO, sha256=VIDEO_HASH, title="Hygiene Education Against the Flu",
                      page=notes["url"], license="https://creativecommons.org/licenses/by/4.0/"), \
        read(ROOT / "video-results/mms.json")
    for key in ("psea", "fable"):
        data = read(RESULTS / "additional" / f"{key}.json")
        yield key, data["source"], data["segments"]


def build(lab, out):
    import numpy as np
    from video_trial import audio, RATE
    archive = out.with_suffix(".zip")
    if archive.exists() or out.exists():
        raise FileExistsError("Select a new --out path to keep other review files intact")
    (out / "clips").mkdir(parents=True)
    credits = ["These public Rohingya clips are from Bengal Creative Media. Audio was extracted, "
               "resampled to 16 kHz mono and split into short clips. Some speech boundaries "
               "may be incomplete. The second video concerns preventing exploitation and abuse."]
    items = []
    for key, meta, rows in sources():
        samples = audio(lab / meta["file"], meta["sha256"])
        credits.append(f"{key} — {meta['title']}\n{meta['page']}\n{meta['license']}")
        for i, r in enumerate(rows, 1):
            name = f"{key}-{i:03d}"
            start, end = (round(r[k]*RATE) for k in ("start","end"))
            if not 0 <= start < end <= len(samples):
                raise ValueError(f"Clip boundaries invalid for {name}")
            pcm = np.clip(np.rint(samples[start:end]*32768), -32768, 32767).astype("<i2")
            path = out / "clips" / f"{name}.wav"
            with wave.open(str(path),"wb") as w:
                w.setparams((1, 2, RATE, len(pcm), "NONE", "not compressed"))
                w.writeframes(pcm.tobytes())
            items.append(dict(id=name, sha256=digest(path), frames=len(pcm)))
    if len({r["id"] for r in items}) != len(items):
        raise ValueError("Duplicate clip ID")
    manifest = dict(version=1, clips=items)
    manifest["set"] = hashlib.sha256(json.dumps(manifest,sort_keys=True).encode()).hexdigest()
    (out/"manifest.json").write_bytes((json.dumps(manifest,indent=2)+"\n").encode())
    (out/"CREDITS.txt").write_text("\n\n".join(credits)+"\n", encoding="utf8")
    template = (ROOT/"review_template.html").read_text(encoding="utf8")
    (out/"index.html").write_text(template.replace("/*CLIP_MANIFEST*/null",json.dumps(manifest)),
                                   encoding="utf8")
    with zipfile.ZipFile(archive,"x",zipfile.ZIP_DEFLATED) as z:
        for path in sorted(out.rglob("*")):
            if path.is_file():
                z.write(path,path.relative_to(out))
    with zipfile.ZipFile(archive) as z:
        if z.testzip() or len(z.namelist()) != len(items)+3:
            raise ValueError("Incomplete review archive")
    print(len(items), "clips", round(sum(i["frames"] for i in items)/RATE,1), "s", archive)


def index_review(doc, manifest):
    if doc["set"] != manifest["set"] or not doc["reviewer"].strip():
        raise ValueError("Wrong clip set or missing reviewer code")
    allowed = {r["id"] for r in manifest["clips"]}
    rows = {}
    for row in doc["entries"]:
        key = row["id"]
        if key in rows or key not in allowed:
            raise ValueError("Duplicate or unknown clip")
        if row["status"] not in ("ok","unclear","cut","no_speech","draft"):
            raise ValueError("Unexpected review status")
        if row["status"] == "ok" and not all(normalize(row[k]) for k in ("rhg","en")):
            raise ValueError("Empty completed transcription or translation")
        rows[key] = row
    return rows


def compare(manifest, a, b, hypotheses):
    from rapidfuzz.distance import Levenshtein
    if normalize(a["reviewer"]).casefold() == normalize(b["reviewer"]).casefold():
        raise ValueError("Use different reviewer codes and independent submissions.")
    first, second = [index_review(doc,manifest) for doc in (a,b)]
    agreed, missing, reconcile = [], [], []
    errors = words = 0
    for item in manifest["clips"]:
        k = item["id"]
        x, y = first.get(k), second.get(k)
        if not x or not y or "draft" in (x["status"],y["status"]):
            missing.append(k)
        elif x["status"] != "ok" or y["status"] != "ok" or any(
                normalize(x.get(field, "")) != normalize(y.get(field, "")) for field in ("rhg","en","ms")):
            reconcile.append(k)
        else:
            agreed.append(k)
            ref = normalize(x["rhg"]).split()
            words += len(ref)
            errors += Levenshtein.distance(ref,normalize(hypotheses[k]).split())
    return dict(agreed=agreed, incomplete=missing, needs_review=reconcile,
                identical_entries=a["entries"] == b["entries"],
                agreed_reference_words=words, word_edits=errors,
                asr_wer_on_exact_agreement_subset=errors/words if words else None)


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--lab",type=Path, default=LAB)
    p.add_argument("--out",type=Path, default=LAB/"listening-review")
    p.add_argument("--compare",nargs=2,type=Path,metavar=("FIRST","SECOND"))
    args = p.parse_args()
    if args.compare:
        manifest = read(args.out/"manifest.json")
        body = {k:manifest[k] for k in ("version","clips")}
        if hashlib.sha256(json.dumps(body,sort_keys=True).encode()).hexdigest() != manifest["set"]:
            raise ValueError("The clip manifest changed after the packet was created")
        for row in manifest["clips"]:
            if digest(args.out/"clips"/(row["id"]+".wav")) != row["sha256"]:
                raise ValueError("Review audio has changed")
        hypotheses = {f"{key}-{i:03d}":r["mms"] for key, _, rows in sources()
                      for i,r in enumerate(rows,1)}
        if list(hypotheses) != [r["id"] for r in manifest["clips"]]:
            raise ValueError("Review set does not match the recognition results")
        report = compare(manifest,*map(read,args.compare),hypotheses)
        print(json.dumps(report,indent=2))
    else:
        build(args.lab, args.out)
