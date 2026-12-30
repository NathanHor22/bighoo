import json
import re
import unittest

from rhg_audit import OUT, Spelling, build, flags, training_ids
from rhg_data import load


class AuditTest(unittest.TestCase):
    def test_numeric_screen(self):
        self.assertIn("different_digits", flags("a 1993", "a 1933"))
        self.assertIn("different_small_numbers", flags("9 x 3", "nine minus six"))
        self.assertFalse(flags("x 3,400", "y 3,400"))
        self.assertEqual(flags("no", "no"), ["identical_sides"])

    def test_unseen_or_ambiguous(self):
        spell = Spelling(["tua*ra", "hota", "ho'ta"])
        self.assertEqual(spell.convert("tuáñra hóta 10 Éva 2tuáñra")[0],
                         "tua*ra hóta 10 Éva 2tuáñra")
        self.assertEqual(spell.convert("tua*ra hóta"), ("tua*ra hóta", []))

    def test_audit_reproduces(self):
        stats, replay = build()
        for name, report in [("issues", stats), ("spelling", replay)]:
            self.assertEqual(json.loads((OUT / f"{name}.json").read_text(encoding="utf8")),
                             json.loads(json.dumps(report)))
        data, split = load()
        ids = training_ids(data, split)
        self.assertEqual(ids, training_ids({i: data[i] for i in split["train"]}, split))
        self.assertEqual(len(ids), 3995)
        self.assertNotIn(2823, ids)
        self.assertFalse(set(ids) & set(split["test"] + split["dev"]))
        self.assertEqual(len(replay), 35)
        for row in replay:
            self.assertEqual(re.findall(r"\d+", row["candidate"]), re.findall(r"\d+", row["original"]))
