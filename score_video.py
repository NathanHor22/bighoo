"""Score existing local outputs. No model sees notes.json at inference time."""
import argparse
import hashlib
from pathlib import Path
import json
import statistics

from video_trial import tokens
from translation import PhraseBank


def clock(seconds):
    sec, ms = divmod(round(seconds * 1000), 1000)
    return f"00:{sec//60:02d}:{sec%60:02d},{ms:03d}"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--lab", type=Path, default=Path("D:/bighoo-lab"))
    parser.add_argument("--out", type=Path, default=Path("video-results"))
    args = parser.parse_args()
    directory = args.out

    def load(stem):
        return json.loads((directory / (stem + ".json")).read_text(encoding="utf8"))

    notes = load("notes")
    mms, omni, lid, lid15, opus, hy = map(load, ("mms", "omni", "lid", "lid15", "translate", "hy"))
    assert len(notes["captions"]) == len(mms) == 35
    for a, b, c, d, e in zip(mms, omni, lid, opus, hy, strict=True):
        assert all((x["start"], x["end"]) == (a["start"], a["end"]) for x in (b, c, d, e))
        assert a["mms"] == d["mms"] == e["mms"]
    assert all(a["end"] <= b["start"] for a, b in zip(mms, mms[1:]))
    assert lid15[0]["start"] == 0 and lid15[-1]["end"] > mms[-1]["end"]

    lexicon = {entry["id"]: entry for entry in map(json.loads,
               (args.lab / "lexicon.jsonl").read_text(encoding="utf8").splitlines())}
    roots, expected = {}, {}
    for word, spec in notes["probes"].items():
        terms = [lexicon[i] for i in spec["ids"]]
        assert all(t["english"].casefold() == word for t in terms)
        roots[word] = tuple(tokens(t["rohingyalish"])[0] for t in terms)
        expected[word] = set(spec["windows"])
    # One English caption covers two ASR windows. Score the concept once.
    units = {i: [i] if i != 24 else [24, 25] for i in range(1, 36) if i != 25}

    def matches(data, key):
        found = {word: set() for word in roots}
        for i, indices in units.items():
            parts = tokens(" ".join(data[j-1][key] for j in indices))
            for word, starts in roots.items():
                if any(token.startswith(starts) for token in parts):
                    found[word].add(i)
        return found

    def hits(actual):
        return sum(len(expected[k] & actual[k]) for k in roots)

    actual, other = matches(mms, "mms"), matches(omni, "omni")
    total = sum(map(len, expected.values()))
    bank = PhraseBank()
    loose_bank = {tuple(tokens(s)) for s in bank.index}
    loose = sum(tuple(tokens(row["mms"])) in loose_bank for row in mms)
    times = [r["inference_ms"] for r in mms]
    summary = {
        "video_seconds": lid15[-1]["end"],
        "padded_audio_seconds": round(sum(r["end"]-r["start"] for r in mms), 3),
        "speech_windows": len(mms),
        "nonempty_transcripts": sum(bool(r["mms"]) for r in mms),
        "asr_word_error_rate": None,
        "caption_units": len(units),
        "expected_concept_locations": total,
        "mms_root_hits": hits(actual),
        "omni_root_hits": hits(other),
        "mms_extra_root_hits": sum(len(actual[w]-expected[w]) for w in roots),
        "mms_warm_seconds": round(sum(times)/1000, 4),
        "mms_median_window_ms": statistics.median(times),
        "mms_exact_bank_hits": sum(r["exact_match"] is not None for r in mms),
        "mms_folded_bank_hits": loose,
        "rhg_top1_speech": sum(r["lid"][0] == "rhg" for r in lid),
        "rhg_top3_speech": sum("rhg" in r["lid"] for r in lid),
        "rhg_top1_15s": sum(r["lid"][0] == "rhg" for r in lid15),
        "blocks_15s": len(lid15),
    }
    # A manual reading of this run's English predictions, never an automatic
    # score inherited by different predictions or revised caption notes.
    reviewed = {"hy": "8d0067359a042f03", "translate": "5d4c8a544e1432b2",
                "notes": "8cde75a91776205f"}
    same_run = all(hashlib.sha256((directory / (k + ".json")).read_bytes())
                   .hexdigest().startswith(v) for k, v in reviewed.items())
    verdict = "English predictions require a new comparison against the caption summaries."
    if same_run:
        summary["english_caption_review"] = {
            "method": "Assistant judgment against English subtitles, no native transcript",
            "units": len(units), "opus_passes": 0, "hy_passes": 0, "hy_with_hints_passes": 0,
        }
        verdict = (
            "**English translation failed on this clip.** In an assistant review against the "
            "English captions, none of the 34 units preserved the central meaning in any of "
            "the three paths. A pass required the main action, participants and any crucial "
            "negation to survive without a conflicting or invented event. At 01:19 the family "
            "becomes sick. The dictionary-assisted prediction invents a detainee. At 03:04 "
            "MMS captured the roots for hands and soap, but the English handwashing instruction "
            "was lost. This evaluates the combined system. A fluent reviewer with the audio "
            "would be needed to locate individual transcription errors."
        )
    print(json.dumps(summary, indent=2))
    (directory / "summary.json").write_text(json.dumps(summary, indent=2)+"\n", encoding="utf8")
    subs = [f"{n}\n{clock(a['start'])} --> {clock(a['end'])}\n{a['mms']}\n"
            for n, a in enumerate(mms, 1)]
    (directory / "rohingya-draft.srt").write_text("\n".join(subs), encoding="utf-8-sig")
    report = [
        "# Rohingya video test",
        f"[{notes['source']}]({notes['url']})",
        verdict,
        "The transcript is machine-generated. The English summaries below are paraphrases of the on-screen subtitles. They were kept separate from inference. All three English predictions are experimental and unverified.",
        "## What the numbers mean",
        f"MMS recognized text in {summary['nonempty_transcripts']} of {len(mms)} windows. The video has no verified verbatim Rohingya transcript, so word error rate remains unknown. A single caption spans windows 24 and 25. The audit groups these together, leaving {len(units)} units.",
        f"An exploratory search for ten selected concepts found {hits(actual)} of {total} expected locations in MMS and {hits(other)} in Omni. The code checks for a dictionary prefix at the beginning of a word after stripping accents. Each concept counts at most once per unit. Parentheses show matching unit numbers. These counts can miss synonyms or count accidental matches. MMS also produced {summary['mms_extra_root_hits']} matches outside the chosen locations. The spot check cannot establish sentence accuracy.",
        "| Concept | Prefixes | Expected | MMS | Omni |\n|---|---|---:|---|---|\n" +
        "\n".join(f"| {w} | {', '.join(roots[w])} | {len(expected[w])} | " +
                  " | ".join(f"{len(a[w]&expected[w])} ({', '.join(map(str, sorted(a[w]&expected[w]))) or '—'})"
                             for a in [actual, other]) + " |" for w in roots),
        f"Across {len(lid)} speech windows MMS-LID ranked Rohingya first {summary['rhg_top1_speech']} times and in its top three {summary['rhg_top3_speech']} times. On contiguous 15-second blocks including the last partial block, it ranked Rohingya first {summary['rhg_top1_15s']} of {len(lid15)} times. Both runs use a single video labeled Rohingya. MMS recognition was always forced to rhg.",
        f"The exact lookup returned {summary['mms_exact_bank_hits']} matches from 5,000 pairs. Folding case, punctuation and accents still yielded {loose} full-window matches. A window may contain multiple sentences. The ASR and the sentence bank use different spelling conventions.",
        f"Warm, serial MMS on a desktop RTX 3060 took {sum(times)/1000:.2f} s for {summary['padded_audio_seconds']:.2f} s of padded audio, median {statistics.median(times):.1f} ms per completed window. Timing includes feature extraction, inference and decoding. It excludes loading, waiting for speech, segmentation, translation and playback.",
        "## Review by timestamp",
        "The window number matches the draft SRT. Read the subtitle summary against each prediction. Matching a noun alone cannot establish the action, participants or negation.",
    ]
    for i, indices in units.items():
        a = i-1
        def merged(data, key):
            return " / ".join(data[j-1][key] for j in indices)
        target = [w for w in roots if i in expected[w]]
        report.extend([
            f"### {i}{'–25' if i==24 else ''} · {clock(mms[a]['start'])[3:]} – {clock(mms[indices[-1]-1]['end'])[3:]}",
            "**Caption meaning**  \n" + notes["captions"][a],
            "**MMS Rohingya draft**  \n" + merged(mms, "mms"),
            "**Omni draft**  \n" + merged(omni, "omni"),
            "**MMS keyword check**  \n" +
            (", ".join(w + (" ✓" if i in actual[w] else " ×") for w in target) or "No selected term"),
            "**OPUS English draft**  \n" + merged(opus, "draft_en"),
            "**Hy-MT2 English draft**  \n" + merged(hy, "direct_en"),
            "**Hy-MT2 with dictionary hints**  \n" + merged(hy, "guided_en"),
        ])
    report.extend(["## Sources",
        f"The [RohingyaLanguage.org lexicon]({notes['lexicon']}) supplies Latin-script forms and English glosses. [CLEAR Global Gamayun](https://huggingface.co/datasets/CLEAR-Global/Gamayun-kits) supplies the full-sentence lookup. The video, dictionary and sentence bank are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). This report groups and paraphrases captions, normalizes selected forms and adds model outputs.",
        "The source was decoded locally. Per-window language guesses come from MMS-LID-4017. "
        "The speech models were [MMS-1B-All](https://huggingface.co/facebook/mms-1b-all/tree/3d33597edbdaaba14a8e858e2c8caa76e3cec0cd) "
        "with its rhg adapter and an independent, unforced Omni 300M CTC quantized ONNX baseline. "
        "The English candidates use the same MMS text with OPUS mul-eng (2024-08-17), "
        "[Hy-MT2 1.8B Q4_K_M](https://huggingface.co/tencent/Hy-MT2-1.8B-GGUF) directly, "
        "or Hy-MT2 with automatically retrieved dictionary prefixes. The glossary experiment can "
        "supply irrelevant word senses and runs only in this trial.",
        "Research only. Do not rely on the drafts for an encounter or as training labels."])
    (directory / "review.md").write_text("\n\n".join(report)+"\n", encoding="utf8")


if __name__ == "__main__":
    main()
