"""Reproduce desktop text tests, with exact phrase recall separated from model inference."""
import json
import re
import time
from collections import Counter
from math import log

from translation import ROOT, LocalMT, PhraseBank, normalize

SEEN = (1521, 3918, 1808, 790, 4918)
NEW = (236, 242, 276, 330, 375, 513, 555, 918, 980, 1017)
BANGLA = (
    ("আমার নাম রহিম।", "My name is Rahim."),
    ("আমি জানি না।", "I don't know."),
    ("আমি ঘটনাটা দেখিনি।", "I didn't see the incident."),
    ("আমার ভাই হাসপাতালে আছে।", "My brother is in the hospital."),
    ("আমি তিন দিন আগে এসেছি।", "I arrived three days ago."),
    ("আমার ফোন হারিয়ে গেছে।", "I lost my phone."),
    ("আমার একটু পানি দরকার।", "I need some water."),
    ("আমার একজন দোভাষী দরকার।", "I need an interpreter."),
    ("আমার সঙ্গে দুইজন আছে।", "There are two people with me."),
    ("আমি ওকে চিনি না।", "I don't know that person."),
)


def words(line):
    return set(re.findall(r"[\w*']+", line.casefold()))


def run():
    bank = PhraseBank()
    rows = {line: (s, t) for s, entries in bank.index.items() for t, line in entries.items()}
    tests = set(SEEN + NEW)
    held_sources = {normalize(rows[i][0]).casefold() for i in tests}
    held_targets = {normalize(rows[i][1]).casefold() for i in tests}
    pool = [(i, s, t, words(s)) for i, (s, t) in rows.items()
            if s.casefold() not in held_sources and t.casefold() not in held_targets]
    counts = Counter(token for *_, tokens in pool for token in tokens)
    report = []

    def neighbours(source):
        tokens = words(source)
        def score(row):
            common = tokens & row[-1]
            return sum(log((len(pool) + 1) / counts[w]) for w in common) / (1 + len(tokens | row[-1]))
        return [r for r in sorted(pool, key=score, reverse=True)[:5] if score(r) > 0]

    def record(**item):
        report.append(item)
        print(json.dumps(item, ensure_ascii=False), flush=True)
        (ROOT / "desktop-results.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    with LocalMT() as mt:
        def timed(text, lang):
            start = time.perf_counter()
            result = mt.translate(text, lang)
            return result, round(1000 * (time.perf_counter() - start))

        for i in NEW + SEEN:
            source, ref = rows[i]
            direct, ms1 = timed(source, "English")
            examples = neighbours(source)
            assert not tests.intersection(j for j, *_ in examples)
            hint = "\n".join(f"{s} translates to {t}" for _, s, t, _ in examples)
            guided = mt.generate("Reference the following translations:\n" + hint +
                "\nTranslate the following text into English. Note that you must ONLY output "
                "the translated result without any additional explanation:\n" + source)
            # Test the second leg with a clean English reference, not a wrong first leg.
            malay, ms2 = timed(ref, "Malay")
            record(source_language="Rohingya", line=i, source=source, reference=ref,
                   raw_english=direct, raw_ms=ms1, retrieved_rows=[x[0] for x in examples],
                   english_with_examples=guided, malay_from_reference=malay, second_leg_ms=ms2)
        for source, ref in BANGLA:
            en, ms1 = timed(source, "English")
            malay, ms2 = timed(en, "Malay")
            record(source_language="Bangla", source=source, reference=ref,
                   raw_english=en, raw_ms=ms1, malay_from_model_english=malay, second_leg_ms=ms2)


if __name__ == "__main__":
    run()
