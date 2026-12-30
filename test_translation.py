import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock
from translation import PhraseBank, interpret


class Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bank = PhraseBank()

    def test_recall_only(self):
        self.assertEqual(len(self.bank.index), 5000)
        for source, mapping in self.bank.index.items():
            self.assertEqual(self.bank.match(source), next(iter(mapping.items())))
            self.assertIsNone(self.bank.match(source+" unknown"))

    def test_out_of_scope(self):
        mt = Mock()
        for s in ("Melissa hoRe", "Melissa hore?", "Melissa hoRe? EXTRA", "An unfamiliar sentence."):
            result = interpret("Rohingya",s,self.bank,mt)
            self.assertFalse(result["english"] or result["malay"])
        mt.translate.assert_not_called()

    def test_conflict(self):
        with tempfile.TemporaryDirectory() as tmp:
            dest = Path(tmp)/"example.tsv"
            dest.write_text("eng\trhg\nOne\tA\nTwo\tA\n",encoding="utf8")
            self.assertIsNone(PhraseBank(dest).match("A"))

    def test_english_only(self):
        result = interpret("Rohingya", " Melissa   hoRe?  ", self.bank, None, False)
        self.assertEqual(result["english"],"Where's Melissa?")
        self.assertEqual(result["malay"],"")

    def test_input_and_intermediate(self):
        mt = Mock()
        mt.translate.side_effect = ["I don't know.", "Saya tidak tahu."]
        result = interpret("Bangla", "আমি জানি না।", self.bank, mt)
        self.assertEqual(result["malay"], "Saya tidak tahu.")
        mt.translate.assert_called_with("I don't know.", "Malay")
        with self.assertRaises(ValueError):
            interpret("Bangla", "English text", self.bank, mt)


if __name__ == "__main__":
    unittest.main()
