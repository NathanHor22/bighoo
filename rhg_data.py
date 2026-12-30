"""Deterministic split for CLEAR Global's 5k Rohingya parallel text."""
import csv
import hashlib
import json
from pathlib import Path
import random
import unicodedata

from translation import RUNTIME, ROOT, normalize

SEED = 741
DATA_HASH = 'eb42307d6908efc0983231b9ff3f52c41a04722b5f87c6fe0d28a6df789da70a'
RESULTS = ROOT / 'rhg-results'
# Earlier desktop examples are development material and stay out of the blind test.
PILOT = {1521, 3918, 1808, 790, 4918, 236, 242, 276, 330, 375, 513, 555, 918, 980, 1017}


def key(text):
    # For duplicate checks only. Do not discard these symbols at model input.
    text = unicodedata.normalize('NFKD', text.casefold())
    return ''.join(c for c in text if c.isalnum())


def records():
    path = RUNTIME / 'rhg.tsv'
    if hashlib.sha256(path.read_bytes()).hexdigest() != DATA_HASH:
        raise ValueError('Unexpected dataset. Do not reuse the published row split.')
    with path.open(encoding='utf-8-sig', newline='') as fh:
        data = {i: (normalize(row['rhg']), normalize(row['eng']))
                for i, row in enumerate(csv.DictReader(fh, delimiter='\t'), 2)}
    if len(data) != 5000 or not all(a and b for a, b in data.values()):
        raise ValueError('Expected 5,000 complete sentence pairs')
    return data


def groups(data):
    import numpy as np
    from rapidfuzz import process, fuzz
    ids = sorted(data)
    parent = list(range(len(ids)))

    def find(i):
        while i != parent[i]:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for side in [0, 1]:
        texts = [key(data[i][side]) for i in ids]
        scores = process.cdist(texts, texts, scorer=fuzz.ratio, score_cutoff=90,
                               workers=4, dtype=np.uint8)
        for i, j in zip(*np.nonzero(np.triu(scores, 1))):
            parent[find(int(i))] = find(int(j))
    result = {}
    for i, n in enumerate(ids):
        result.setdefault(find(i), []).append(n)
    return list(result.values())


def split(data):
    sets = groups(data)
    random.Random(SEED).shuffle(sets)
    valid = [i for g in sets if PILOT.intersection(g) for i in g]
    rest = [g for g in sets if not PILOT.intersection(g)]
    train, test = [], []
    for g in rest:
        if len(test) + len(g) <= 500:
            test.extend(g)
        elif len(valid) + len(g) <= 500:
            valid.extend(g)
        else:
            train.extend(g)
    return {'seed': SEED, 'dataset_sha256': DATA_HASH, 'groups': len(sets),
            'train': sorted(train), 'dev': sorted(valid), 'test': sorted(test)}


def load():
    data = records()
    s = json.loads((RESULTS / 'split.json').read_text(encoding='utf8'))
    assert s['dataset_sha256'] == DATA_HASH
    assert [len(s[k]) for k in ('train', 'dev', 'test')] == [4000, 500, 500]
    assert sorted(s['train'] + s['dev'] + s['test']) == sorted(data)
    assert PILOT <= set(s['dev'])
    return data, s


if __name__ == '__main__':
    data = records()
    s = split(data)
    RESULTS.mkdir(exist_ok=True)
    path = RESULTS / 'split.json'
    if path.exists() and json.loads(path.read_text()) != s:
        raise ValueError('Existing split differs. Refusing to replace it.')
    path.write_text(json.dumps(s, indent=2) + '\n', encoding='utf8')
    load()
    print('Groups:', s['groups'])
    for k in ('train', 'dev', 'test'):
        print(k, len(s[k]), 'English words', sum(len(data[n][1].split()) for n in s[k]))
