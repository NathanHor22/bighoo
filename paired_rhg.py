"""Paired bootstrap over fixed test sentences. Requires sacrebleu 2.6."""
import json
from pathlib import Path

import numpy as np
from sacrebleu.metrics import BLEU, CHRF


def paired_check(rows, reps=2000, seed=741):
    refs = [[r['reference'] for r in rows]]
    indices = np.random.default_rng(seed).integers(len(rows), size=(reps,len(rows)))
    result = {'seed': seed, 'replicates': reps, 'unit': 'held-out sentence pair'}
    for name, measure in [('chrf++', CHRF(word_order=2)), ('bleu', BLEU())]:
        scores, draws = {}, {}
        for label in ('original', 'tuned'):
            text = [r[label] for r in rows]
            scores[label] = measure.corpus_score(text, refs).score
            counts = np.asarray(measure._extract_corpus_statistics(text, refs), dtype=np.int64)
            def score(total):
                return measure._aggregate_and_compute([total.tolist()]).score
            assert abs(score(counts.sum(0)) - scores[label]) < 1e-5
            draws[label] = np.asarray([score(counts[idx].sum(axis=0)) for idx in indices])
        delta = draws['tuned'] - draws['original']
        result[name] = {'difference': round(scores['tuned']-scores['original'], 3),
                        'percentile_95_interval': np.quantile(delta, [.025,.975]).round(3).tolist()}
    return result


if __name__ == '__main__':
    root = Path(__file__).resolve().parent / 'rhg-results' / 'dictionary'
    result = paired_check(json.loads((root/'test.json').read_text(encoding='utf8')))
    (root/'paired.json').write_text(json.dumps(result, indent=2)+'\n', encoding='utf8')
    print(result)
