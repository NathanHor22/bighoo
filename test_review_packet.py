import copy
import unittest
import wave
import zipfile

from review_packet import compare, index_review, read
from rhg_lexicon import LAB
from setup_desktop import digest


class ReviewTests(unittest.TestCase):
    def setUp(self):
        self.manifest = {"set":"abc", "clips":[dict(id=k) for k in ("a","b","c")]}
        self.first = dict(set="abc",reviewer="r1",entries=[
            dict(id="a", status="ok",rhg="a b",en="one"),
            dict(id="b", status="unclear",rhg="",en=""),
        ])
        self.second = dict(copy.deepcopy(self.first),reviewer="r2")

    def test_coverage_and_disagreements(self):
        result = compare(self.manifest,self.first,self.second,{"a":"a c"})
        self.assertEqual(result["agreed"], ["a"])
        self.assertEqual(result["incomplete"], ["c"])
        self.assertEqual(result["needs_review"], ["b"])
        self.assertEqual(result["asr_wer_on_exact_agreement_subset"], .5)
        self.assertTrue(result["identical_entries"])
        self.second["entries"][0]["en"]="different"
        self.assertIsNone(compare(self.manifest,self.first,self.second,{})["asr_wer_on_exact_agreement_subset"])

    def test_reject_invalid_submissions(self):
        with self.assertRaises(ValueError):
            compare(self.manifest,self.first,self.first,{})
        with self.assertRaises(ValueError):
            index_review(dict(self.first,set="xyz"),self.manifest)
        with self.assertRaises(ValueError):
            index_review(dict(self.first,entries=self.first["entries"]*2),self.manifest)
        self.first["entries"][0]["en"]=" "
        with self.assertRaises(ValueError):
            index_review(self.first,self.manifest)

    @unittest.skipUnless((LAB/"listening-review.zip").exists(), "Local review archive not built")
    def test_review_archive(self):
        packet = LAB/"listening-review"
        clips = read(packet/"manifest.json")["clips"]
        self.assertEqual(len(clips),166)
        page = (packet/"index.html").read_text(encoding="utf8")
        self.assertNotIn("/*CLIP_MANIFEST*/", page)
        self.assertNotIn("spelling_en",page)
        self.assertNotIn("raw_en",page)
        self.assertNotIn('"mms"',page)
        with zipfile.ZipFile(packet.with_suffix(".zip")) as z:
            self.assertIsNone(z.testzip())
            self.assertEqual(set(z.namelist()),{"index.html","manifest.json","CREDITS.txt"} |
                             {f"clips/{r['id']}.wav" for r in clips})
            for r in clips:
                path = packet/"clips"/(r["id"]+".wav")
                self.assertEqual(digest(path),r["sha256"])
                self.assertEqual(z.read("clips/"+path.name),path.read_bytes())
                with wave.open(str(path)) as wav:
                    self.assertEqual(wav.getnframes(),r["frames"])
                    self.assertEqual((wav.getframerate(),wav.getnchannels(),wav.getsampwidth()), (16000,1,2))
