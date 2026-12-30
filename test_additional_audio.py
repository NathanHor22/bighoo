import hashlib
import json
import unittest

from rhg_data import RESULTS


class AdditionalAudio(unittest.TestCase):
    def test_held_out_sources(self):
        folder = RESULTS / "additional"
        stats = json.loads((RESULTS / "adapter/metrics.json").read_text(encoding="utf8"))
        for name,n in (("fable",53),("psea",78)):
            payload = (folder / (name + ".json")).read_bytes()
            report = json.loads(payload)
            self.assertEqual(report["adapter_sha256"], stats["adapter_sha256"])
            self.assertIn("creativecommons.org", report["source"]["license"])
            rows = report["segments"]
            self.assertEqual(len(rows), n)
            prev = 0
            for i, row in enumerate(rows,1):
                self.assertEqual(i,row["window"])
                self.assertGreaterEqual(row["start"],prev)
                self.assertLess(row["start"],row["end"])
                self.assertLessEqual(row["end"]-row["start"],18.001)
                self.assertTrue(row["mms"] and row["raw_en"])
                self.assertNotIn("reference",row)
                prev = row["end"]
            if name == "psea":
                review = json.loads((folder/"psea-checks.json").read_text(encoding="utf8"))
                self.assertEqual(hashlib.sha256(payload).hexdigest(), review["predictions_sha256"])
                for r, c in zip(rows[4::5], review["checks"], strict=True):
                    self.assertEqual(c["window"],r["window"])
                    self.assertAlmostEqual(c["midpoint"],(r["start"]+r["end"])/2)
