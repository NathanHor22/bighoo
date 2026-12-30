"""Fast reproducibility checks of the actual GPU run, without loading torch."""
import hashlib
import json
import unittest

from rhg_audit import training_ids, OUT
from rhg_data import load, RESULTS, ROOT


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


class AdapterTest(unittest.TestCase):
    def setUp(self):
        self.folder = RESULTS / "adapter"
        self.stats = read(self.folder / "metrics.json")

    def test_training_selection(self):
        data, split = load()
        history = read(self.folder / "training.json")
        rows, config = history["history"], history["config"]
        self.assertEqual(config["training_rows"], training_ids(data, split))
        self.assertEqual(len(rows), config["epochs"])
        self.assertEqual(sum(r["terms"] for r in rows), 2*config["dataset"]["training_terms"])
        self.assertTrue(set(config["dev_rows"]) <= set(split["dev"]))
        self.assertEqual(history["best_epoch"], max(rows, key=lambda r:r["dev_chrf"])["epoch"])
        self.assertEqual(self.stats["best_epoch"], history["best_epoch"])

    def test_scoring(self):
        data, split = load()
        rows = read(self.folder / "test.json")
        self.assertEqual([r["row"] for r in rows], split["test"])
        old = read(RESULTS / "dictionary/test.json")
        for r, prior in zip(rows, old, strict=True):
            self.assertEqual(data[r["row"]], (r["source"],r["reference"]))
            self.assertEqual(prior["tuned"], r["original"])
        for k in ("original","tuned"):
            self.assertEqual(self.stats[k]["verbatim_matches"],
                             sum(r[k] == r["reference"] for r in rows))
        try:
            from sacrebleu.metrics import BLEU, CHRF
        except ImportError:
            self.skipTest("Install research requirements to recompute overlap scores")
        for k in ("original","tuned"):
            for label, metric in (("chrf++",CHRF(word_order=2)), ("bleu",BLEU())):
                score = metric.corpus_score([r[k] for r in rows], [[r["reference"] for r in rows]])
                self.assertEqual(self.stats[k][label], round(score.score,2))

    def test_replay(self):
        raw = ROOT / "video-results/mms.json"
        self.assertEqual(self.stats["mms_sha256"], hashlib.sha256(raw.read_bytes()).hexdigest())
        replay = read(self.folder / "video.json")
        for r, source, change in zip(replay, read(raw), read(OUT/"spelling.json"), strict=True):
            for key in ("start","end","mms"):
                self.assertEqual(r[key], source[key])
            self.assertEqual(r["candidate"], change["candidate"])
            self.assertNotIn("reference", r)
        self.assertEqual(self.stats["changed_video_outputs"],
                         sum(row["raw_en"] != row["spelling_en"] for row in replay))
        review = read(self.folder / "review.json")
        for name, value in review["hashes"].items():
            self.assertEqual(value,hashlib.sha256((ROOT/name).read_bytes()).hexdigest())
        self.assertEqual(len(review["caption_groups"]),34)
        self.assertEqual(review["caption_groups"][23],[24,25])
        self.assertEqual([n for u in review["caption_groups"] for n in u],list(range(1,36)))
