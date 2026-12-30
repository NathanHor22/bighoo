"""Exploratory input-format checks, separate from training and primary scores."""
import json
from pathlib import Path
import re
import unicodedata

from evaluate_rhg import metrics
from rhg_model import CHECKPOINT, decode, open_model
from rhg_data import load, RESULTS


def plain(text):
    return re.sub(r'[^\w\s*\'-]', '', text.lower())


def stripped(text):
    return re.sub(r"[*'-]", '', plain(text))


def approximate(text):
    # A diagnostic hypothesis only. These substitutions can change meaning.
    text = text.replace('ñ', '*').replace('ç', 'R').replace('c', 'sh')
    text = ''.join(c for c in unicodedata.normalize('NFD', text)
                   if not unicodedata.combining(c))
    return text[:1].upper() + text[1:] + '.'


def run():
    folder = RESULTS / 'evaluation'
    records, split = load()
    test = json.loads((folder / 'test.json').read_text(encoding='utf8'))
    video = json.loads((folder / 'video.json').read_text(encoding='utf8'))
    meta = json.loads((folder / 'metrics.json').read_text(encoding='utf8'))
    assert Path(meta['tuned_path']) == CHECKPOINT
    assert [r['row'] for r in test] == split['test']
    tok, net = open_model(CHECKPOINT)
    references = [r['reference'] for r in test]
    report = {'original_input': meta['tuned']}
    for transform in (plain, stripped):
        preds = []
        for i in range(0, len(test), 120):
            preds.extend(decode(tok, net, [transform(t['source']) for t in test[i:i+120]]))
        report[transform.__name__] = metrics(preds, references)
        print(transform.__name__, report[transform.__name__], flush=True)
    inputs = [approximate(r['mms']) for r in video]
    report['video_trials'] = []
    for row, inp, out in zip(video, inputs, decode(tok, net, inputs), strict=True):
        report['video_trials'].append(dict(start=row['start'], modified=inp, output=out))
        print(row['start'], out, flush=True)
    vocab = set(w.lower() for i in split['train'] for w in records[i][0].split())
    for name, strings in [('test', [r['source'] for r in test]),
                          ('video', [r['mms'] for r in video]), ('converted', inputs)]:
        words = [w.lower() for row in strings for w in row.split()]
        report[name + '_surface_words'] = dict(total=len(words), in_training=sum(
            w in vocab for w in words))
    (folder / 'format_check.json').write_text(
        json.dumps(report, ensure_ascii=False, indent=2)+'\n', encoding='utf8')


if __name__ == '__main__':
    run()
