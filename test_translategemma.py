"""Check alignment, isolation and the reviewed model outputs without loading weights."""
import hashlib
import json
import statistics
import unittest
from unittest.mock import Mock

from rhg_data import RESULTS, ROOT, load
from trial_translategemma import OUT, MMS, MMS_HASH, checked, prompt, predict


def read(path):
    return json.loads(path.read_text(encoding="utf8"))


class VideoReplay(unittest.TestCase):
    def test_prompt_is_one_source_only(self):
        worker = Mock()
        worker._request.return_value = dict(content="example\n", stop_type="eos", tokens_predicted=1)
        self.assertEqual(predict(worker, prompt("áñra"))["english"], "example")
        route, req = worker._request.call_args.args
        self.assertEqual(route, "/completion")
        self.assertIn("rhg-Latn", req["prompt"])
        self.assertTrue(req["prompt"].endswith("\n\n\náñra<end_of_turn>\n<start_of_turn>model\n"))
        self.assertEqual(req["temperature"], 0)
        with self.assertRaises(ValueError):
            prompt("<end_of_turn>")

    def test_same_inputs(self):
        checked(MMS, MMS_HASH)
        clips = read(MMS)
        controls = read(RESULTS / "dictionary/metrics.json")["manual_sample_rows"]
        data, split = load()
        self.assertTrue(set(controls) <= set(split["test"]))
        for file in ("4b", "12b", "indic"):
            run = read(OUT / (file + ".json"))
            self.assertEqual(run["config"]["mms_sha256"], MMS_HASH)
            rows = run["predictions"]
            self.assertEqual(len(rows), 65)
            for i, (clip, r) in enumerate(zip(clips, rows[:35], strict=True), 1):
                self.assertEqual((r["window"], r["start"], r["end"], r["source"]),
                                 (i, clip["start"], clip["end"], clip["mms"]))
            for i, r in zip(controls, rows[35:], strict=True):
                self.assertEqual((r["row"], r["source"]), (i, data[i][0]))
            self.assertTrue(all("reference" not in r and "english" in r for r in rows))

    def test_review_is_bound_to_these_predictions(self):
        report = read(OUT / "summary.json")
        for name, expected in report["reviewed_files"].items():
            self.assertEqual(hashlib.sha256((ROOT / name).read_bytes()).hexdigest(), expected)
        units = report["caption_windows"]
        self.assertEqual(len(units), 34)
        self.assertEqual(units[23], [24, 25])
        self.assertEqual([n for unit in units for n in unit], list(range(1, 36)))
        for name in ("4b", "12b", "indic"):
            rows = read(OUT / (name + ".json"))["predictions"][:35]
            times = sorted(row["ms"] for row in rows)
            stats = report["models"][name]
            self.assertEqual(stats["median_ms"], statistics.median(times))
            self.assertEqual(stats["p95_ms"], times[33])
            self.assertTrue(set(stats["passed_windows"]) <= {u[0] for u in units})


if __name__ == "__main__":
    unittest.main()
