"""Review candidates, never machine-corrected references. No model dependencies."""
from collections import Counter, defaultdict
import json
import re
import unicodedata

from rhg_data import DATA_HASH, RESULTS, ROOT, load, normalize

OUT = RESULTS / "audit"
NUMBERS = "zero one two three four five six seven eight nine ten".split()
WORD = re.compile(r"[^\W\d_]+(?:['*’\-][^\W\d_]+)*", re.UNICODE)


def flags(x, y):
    issues = []
    a, b = [re.findall(r"\d+", t) for t in (x, y)]
    if a and b and Counter(a) != Counter(b):
        issues.append("different_digits")
    if re.search(r"[^\W\d_]\d+[^\W\d_]", x):
        issues.append("digit_inside_word")
    if a and not b and len(a) >= 2:
        small = [str(NUMBERS.index(w)) for w in re.findall("[a-z]+", y.lower()) if w in NUMBERS]
        if len(a) == len(small) and Counter(a) != Counter(small):
            issues.append("different_small_numbers")
    if normalize(x).casefold() == normalize(y).casefold():
        issues.append("identical_sides")
    if min(len(x.split()), len(y.split())) * 5 < max(len(x.split()), len(y.split())):
        issues.append("length_ratio")
    return issues


def audit(data, split):
    # A normalized source with two English renderings deserves human review.
    groups = defaultdict(set)
    for i in split["train"]:
        x, y = data[i]
        groups[normalize(x)].add(normalize(y))
    result = {}
    for part in ("train", "dev", "test"):
        rows = []
        for i in split[part]:
            x, y = data[i]
            reasons = flags(x, y)
            if part == "train" and len(groups[normalize(x)]) > 1:
                reasons.append("multiple_targets")
            if reasons:
                rows.append(dict(row=i, flags=reasons))
        result[part] = rows
    return result


def training_ids(data, split):
    # No dev or test labels participate in filtering.
    excluded = {r["row"] for r in audit(data, dict(train=split["train"], dev=[], test=[]))["train"]}
    return [i for i in split["train"] if i not in excluded]


def fold(text):
    # Hypothesis for this ASR and this Latin-script sentence kit only.
    # Preserve the distinction between the kit's internal R and r.
    text = text.replace("ñ", "*").replace("ç", "R").replace("c", "sh")
    return "".join(c for c in unicodedata.normalize("NFD", text)
                   if not unicodedata.combining(c))


def kit_case(word):
    return "".join(c if c == "R" and i > 0 else c.lower() for i, c in enumerate(word))


class Spelling:
    def __init__(self, texts):
        self.words = {kit_case(w) for x in texts for w in WORD.findall(x)}
        self.candidates = defaultdict(set)
        for w in self.words:
            self.candidates[w.replace("'", "")].add(w)

    def convert(self, source):
        changes = []
        def replace(match):
            w = match.group()
            if not w.islower() or w in self.words or len(w) < 3 or w.isascii():
                return w
            # Do not edit fragments of identifiers containing digits.
            if ((match.start() and source[match.start()-1].isdigit()) or
                    (match.end() < len(source) and source[match.end()].isdigit())):
                return w
            choices = self.candidates.get(fold(w).replace("'", ""), set())
            if len(choices) != 1:
                return w
            new = next(iter(choices))
            changes.append((w, new))
            return new
        return WORD.sub(replace, source), changes


def make_spelling(data, split):
    return Spelling(data[i][0] for i in training_ids(data, split))


def build():
    data, split = load()
    issues = audit(data, split)
    ids = training_ids(data, split)
    spell = make_spelling(data, split)
    raw = json.loads((ROOT / "video-results/mms.json").read_text(encoding="utf8"))
    replay = []
    for n, row in enumerate(raw, 1):
        converted, edits = spell.convert(row["mms"])
        replay.append(dict(window=n, original=row["mms"], candidate=converted, edits=edits))
    train = [data[i][0] for i in ids]
    stats = dict(dataset_sha256=DATA_HASH, flagged=issues, kept_train=len(ids),
                 dev_unchanged=len(split["dev"]), test_unchanged=len(split["test"]),
                 vocabulary=len(spell.words), top_forms=Counter(
                    kit_case(w) for s in train for w in WORD.findall(s)).most_common(25),
                 sentence_features={marker:sum(marker in s for s in train)
                                    for marker in ["*", "'", "-", "no'", "R"]},
                 edited_windows=sum(bool(r["edits"]) for r in replay),
                 edits=sum(len(r["edits"]) for r in replay))
    return stats, replay


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    stats, replay = build()
    for name, values in [("issues", stats), ("spelling", replay)]:
        (OUT / f"{name}.json").write_bytes((json.dumps(values, ensure_ascii=False, indent=2)+"\n").encode())
    print({part:len(r) for part,r in stats["flagged"].items()}, stats["kept_train"],
          "training pairs retained,", stats["edits"], "experimental edits")
