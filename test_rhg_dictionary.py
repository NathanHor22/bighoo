"""Regression checks for the joint training set and matched video comparison."""
import hashlib
import json
import unittest

from rhg_data import ROOT, RESULTS, key, load
from rhg_lexicon import MIX, REPORT, training_terms


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


class DictionaryTrial(unittest.TestCase):
    def test_counts(self):
        info = read(REPORT/'dataset.json')
        self.assertEqual(sum(info['excluded'].values()) + info['training_terms'],
                         info['dictionary_rows'])
        self.assertEqual(info['training_sentences'], 4000)
        train = read(RESULTS/'rhg-en-lex1-train.json')
        self.assertEqual(train['dataset'], info)
        self.assertEqual(train['best_epoch'], max(train['history'],
                         key=lambda e: e['dev_chrfpp_128'])['epoch'])
        self.assertTrue(set(train['dev_sample']) <= set(load()[1]['dev']))

    @unittest.skipUnless(MIX.is_file(), 'The combined dataset is on the local training drive')
    def test_separation(self):
        terms, meta = training_terms()
        self.assertEqual(hashlib.sha256(MIX.read_bytes()).hexdigest(), meta['combined_sha256'])
        data, split = load()
        self.assertEqual(len({x.casefold() for _, x, _ in terms}), len(terms))
        for field in (0, 1):
            reserved = {key(data[i][field]) for i in split['dev'] + split['test']}
            self.assertFalse(reserved & {key(t[field+1]) for t in terms})

    def test_same_audio(self):
        raw = read(ROOT/'video-results'/'mms.json')
        replay = read(REPORT/'mms.json')
        translations = read(REPORT/'video.json')
        self.assertEqual(len(raw), 35)
        for old, new, pair in zip(raw, replay, translations, strict=True):
            for field in ('start', 'end', 'mms'):
                self.assertEqual(old[field], new[field])
                self.assertEqual(new[field], pair[field])

    def test_baseline_and_metrics(self):
        metrics = read(REPORT/'metrics.json')
        self.assertEqual(metrics['combined_sha256'], read(REPORT/'dataset.json')['combined_sha256'])
        for name in ('test.json', 'video.json'):
            previous = read(RESULTS/'evaluation'/name)
            current = read(REPORT/name)
            for old, new in zip(previous, current, strict=True):
                for field in set(old) - {'original', 'tuned'}:
                    self.assertEqual(old[field], new[field])
                self.assertEqual(old['tuned'], new['original'])
        self.assertEqual(metrics['original']['sentences'], 500)
        for filename, metric in [('term_recall.json', 'seen_terms'),
                                 ('video_word_recall.json', 'seen_video_words')]:
            terms = read(REPORT/filename)
            for label in ('original', 'tuned'):
                score = metrics[label][metric]
                self.assertEqual(score['count'], len(terms))
                self.assertEqual(score['exact_folded'], sum(
                    key(t['reference']) == key(t[label]) for t in terms))
