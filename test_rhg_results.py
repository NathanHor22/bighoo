"""Check that the saved evaluation really uses the reserved rows and audio."""
import json
import unittest

from rhg_data import RESULTS, ROOT, key, load


def read_json(path):
    return json.loads(path.read_text(encoding='utf8'))


class TranslationTrial(unittest.TestCase):
    def test_no_shared_prompts_or_references(self):
        data, split = load()
        for side in (0, 1):
            used = set()
            for part in ('train', 'dev', 'test'):
                group = {key(data[i][side]) for i in split[part]}
                self.assertFalse(used & group)
                used.update(group)

    def test_checkpoint_selection(self):
        _, split = load()
        for run in ('rhg-en-v2', 'rhg-en-stage2'):
            log = read_json(RESULTS / (run + '-train.json'))
            self.assertEqual(len(log['dev_sample']), 128)
            self.assertTrue(set(log['dev_sample']) <= set(split['dev']))
            best = max(log['history'], key=lambda x: x['dev_chrfpp_128'])
            self.assertEqual(best['epoch'], log['best_epoch'])

    def test_heldout_cases(self):
        data, split = load()
        folder = RESULTS / 'evaluation'
        rows = read_json(folder / 'test.json')
        report = read_json(folder / 'metrics.json')
        self.assertEqual([r['row'] for r in rows], split['test'])
        for row in rows:
            self.assertEqual(data[row['row']], (row['source'], row['reference']))
        for model in ('original', 'tuned'):
            self.assertEqual(report[model]['sentences'], len(rows))
            self.assertEqual(report[model]['verbatim_matches'],
                             sum(r[model] == r['reference'] for r in rows))
        self.assertTrue(set(report['manual_sample_rows']) <= set(split['test']))

    def test_audio_inputs_unchanged(self):
        raw = read_json(ROOT / 'video-results' / 'mms.json')
        outputs = read_json(RESULTS / 'evaluation' / 'video.json')
        self.assertEqual(len(outputs), 35)
        for src, out in zip(raw, outputs, strict=True):
            for field in ('mms', 'start', 'end'):
                self.assertEqual(src[field], out[field])
            self.assertEqual(set(out), {'mms', 'start', 'end', 'original', 'tuned'})
