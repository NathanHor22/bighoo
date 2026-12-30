"""Process two additional public videos locally. Never use captions as model inputs."""
import argparse
import json
from pathlib import Path

from rhg_lexicon import LAB
from video_trial import RATE, audio, mms, regions

CLIPS = {
    "psea": dict(file="rohingya-psea.webm", duration=554.983,
                 title="Rohingya PSEA Animation (w. Subtitles)",
                 license="https://creativecommons.org/licenses/by/3.0/",
                 page="https://commons.wikimedia.org/wiki/File:Rohingya_PSEA_Animation_(w._Subtitles)_(1L_orFryEgM).webm",
                 url="https://upload.wikimedia.org/wikipedia/commons/5/56/Rohingya_PSEA_Animation_%28w._Subtitles%29_%281L_orFryEgM%29.webm",
                 sha256="1a6d1a356106bf829e94b220a107a0bae6151ab5d3b0abbe87b87e0f4bbc2e8f"),
    "fable": dict(file="rohingya-fable.webm", duration=335.09,
                  title="Fuwa edde bag (The Boy and the Tiger)",
                  license="https://creativecommons.org/licenses/by/4.0/",
                  page="https://commons.wikimedia.org/wiki/File:Fuwa_edde_bag_(The_Boy_and_the_Tiger).webm",
                  url="https://upload.wikimedia.org/wikipedia/commons/2/23/Fuwa_edde_bag_%28The_Boy_and_the_Tiger%29.webm",
                  sha256="f6afc2ba9cf3f0263d4a9fa593e50a847d0484a930039083ba7e5723a01f85bb"),
}


def run(lab, directory):
    from video_trial import np
    pending = []
    for stem, meta in CLIPS.items():
        out = directory / stem
        out.mkdir(parents=True, exist_ok=True)
        if (out / "asr.json").exists():
            print("Already processed", stem)
            continue
        samples = audio(lab / meta["file"], meta["sha256"])
        spans = regions(samples, lab / "vad.onnx")
        if abs(len(samples)/RATE - meta["duration"]) > 1 or not spans:
            raise ValueError("Unexpected audio length or no speech")
        # Bound attention memory on long speech runs, with no dropped samples.
        parts = []
        for start, end in spans:
            count = int(np.ceil((end-start)/(RATE*18)))
            edges = np.linspace(start, end, count+1, dtype=int).tolist()
            parts.extend(zip(edges, edges[1:]))
        print(stem, len(parts), "windows", flush=True)
        pending.append((out, meta, samples, parts))
    if not pending:
        return
    clips = [x[a:b] for _, _, x, parts in pending for a, b in parts]
    predictions = mms(lab, clips, compact=True)
    for out, meta, samples, parts in pending:
        rows = []
        for i,(a,b) in enumerate(parts, 1):
            text, ms = next(predictions)
            rows.append(dict(window=i, start=a/RATE, end=b/RATE, mms=text, ms=ms))
            if i%25 == 0:
                print(meta["file"], i, "/", len(parts), flush=True)
        result = dict(author="Bengal Creative Media", source=meta, model="MMS rhg",
                      settings="BF16 on CUDA, float32 on CPU, 18 second maximum",
                      segments=rows)
        tmp = out / "asr.tmp"
        tmp.write_bytes((json.dumps(result, ensure_ascii=False, indent=2)+"\n").encode())
        tmp.replace(out / "asr.json")
        print("Finished", out.name, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--lab", type=Path, default=LAB)
    parser.add_argument("--out", type=Path, default=LAB / "review")
    args = parser.parse_args()
    run(args.lab, args.out)
