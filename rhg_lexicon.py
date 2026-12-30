"""Build the joint fine-tuning set without reading video inputs or captions."""
from collections import Counter, defaultdict
import csv
import hashlib
import io
import json
from pathlib import Path
import re

from rhg_data import key, load, RESULTS, normalize, DATA_HASH

LEX_SHA = '0e4a9762d053dee2acca505ed5f7ab2f947c6494f0974897caeca2ae2bcb0eba'
LAB = Path('D:/bighoo-lab')
MIX = LAB / 'rhg-joint.tsv'
REPORT = RESULTS / 'dictionary'


def usable_terms(lexicon, data, split):
    import numpy as np
    from rapidfuzz import process, fuzz
    senses = defaultdict(set)
    for row in lexicon:
        source = normalize(row['rohingyalish']).casefold()
        senses[source].add(normalize(row['english']).casefold())
    counts = Counter()
    unique = {}
    for row in lexicon:
        x, y = normalize(row['rohingyalish']), normalize(row['english'])
        if not x or not y:
            counts['empty'] += 1
        elif len(senses[x.casefold()]) != 1:
            counts['multiple_english_glosses'] += 1
        elif (not re.fullmatch(r"[^\W_]+(?:[ ’'-][^\W_]+)*", x)
              or not re.fullmatch(r"[a-zA-Z]+(?:[ ’'-][a-zA-Z]+)*", y)
              or len(x.split()) > 6 or len(y.split()) > 4
              or len(key(x)) < 2):
            counts['format_or_length'] += 1
        elif x.casefold() in unique:
            counts['duplicate'] += 1
        else:
            unique[x.casefold()] = (row['id'], x, y)
    terms = list(unique.values())
    # Match whole strings on either side. Sharing individual words with
    # a held-out sentence is expected in vocabulary training.
    reserved = split['dev'] + split['test']
    omit = np.zeros(len(terms), dtype=bool)
    for side in (0, 1):
        scores = process.cdist([key(t[side+1]) for t in terms],
                               [key(data[n][side]) for n in reserved],
                               scorer=fuzz.ratio, score_cutoff=90, workers=3, dtype=np.uint8)
        omit |= (scores != 0).any(axis=1)
    counts['near_reserved_sentence'] = int(omit.sum())
    kept = [t for t, drop in zip(terms, omit, strict=True) if not drop]
    assert len(kept) + sum(counts.values()) == len(lexicon)
    return kept, dict(counts)


def build():
    data, split = load()
    raw = (LAB / 'lexicon.jsonl').read_bytes()
    if hashlib.sha256(raw).hexdigest() != LEX_SHA:
        raise ValueError('Check the dictionary version before rebuilding')
    lexicon = [json.loads(line) for line in raw.splitlines()]
    terms, excluded = usable_terms(lexicon, data, split)
    stream = io.StringIO()
    writer = csv.writer(stream, delimiter='\t', lineterminator='\n')
    writer.writerow(['kind', 'id', 'rhg', 'eng'])
    for i in split['train']:
        writer.writerow(['sentence', i, *data[i]])
    for t in terms:
        writer.writerow(['term', *t])
    payload = stream.getvalue().encode('utf8')
    report = {'sentence_bank_sha256': DATA_HASH, 'lexicon_sha256': LEX_SHA,
              'dictionary_rows': len(lexicon), 'excluded': excluded,
              'training_terms': len(terms), 'training_sentences': len(split['train']),
              'validation': len(split['dev']), 'test': len(split['test']),
              'combined_sha256': hashlib.sha256(payload).hexdigest()}
    if MIX.exists() and MIX.read_bytes() != payload:
        raise FileExistsError(f'Unexpected data already at {MIX}')
    if not MIX.exists():
        MIX.write_bytes(payload)
    REPORT.mkdir(exist_ok=True)
    (REPORT/'dataset.json').write_text(json.dumps(report, indent=2)+'\n', encoding='utf8')
    print(json.dumps(report, indent=2))


def training_terms():
    info = json.loads((REPORT/'dataset.json').read_text(encoding='utf8'))
    payload = MIX.read_bytes()
    if hashlib.sha256(payload).hexdigest() != info['combined_sha256']:
        raise ValueError('Combined training data changed')
    data, split = load()
    rows = list(csv.DictReader(io.StringIO(payload.decode('utf8')), delimiter='\t'))
    sentences = [(int(r['id']), r['rhg'], r['eng']) for r in rows if r['kind'] == 'sentence']
    assert sentences == [(i, *data[i]) for i in split['train']]
    terms = [(int(r['id']), r['rhg'], r['eng']) for r in rows if r['kind'] == 'term']
    assert len(terms) == info['training_terms']
    return terms, info


if __name__ == '__main__':
    build()
