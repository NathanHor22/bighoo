"""Evaluate base and fine-tuned checkpoints without any phrase lookup."""
import argparse
from collections import Counter
import gc
import json
import random
from pathlib import Path
from time import perf_counter

from sacrebleu.metrics import BLEU, CHRF
from rhg_data import load, key, RESULTS, ROOT, SEED
from rhg_model import open_model, decode, LAB, CHECKPOINT, torch


def metrics(predictions, references):
    if len(predictions) != len(references) or not predictions:
        raise ValueError('Expected one prediction per reference')
    return {
        'sentences': len(references),
        'chrf++': round(CHRF(word_order=2).corpus_score(predictions, [references]).score, 2),
        'bleu': round(BLEU().corpus_score(predictions, [references]).score, 2),
        'verbatim_matches': sum(a == b for a, b in zip(predictions, references)),
        'case_punctuation_folded_matches': sum(key(a) == key(b) for a, b in zip(predictions, references)),
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--base', type=Path, default=LAB/'base')
    parser.add_argument('--model', type=Path, default=CHECKPOINT)
    parser.add_argument('--out', type=Path, default=RESULTS/'evaluation')
    parser.add_argument('--video', type=Path, default=ROOT/'video-results'/'mms.json')
    parser.add_argument('--check-dictionary', action='store_true',
                        help='Measure recall of seen dictionary items separately from sentence translation.')
    args = parser.parse_args()
    if args.check_dictionary and args.out.resolve() == (RESULTS/'evaluation').resolve():
        parser.error('Choose a new --out directory to keep the first evaluation intact')
    data, s = load()
    cases = [{'row': i, 'source': data[i][0], 'reference': data[i][1]} for i in s['test']]
    videos = json.loads(args.video.read_text(encoding='utf8'))
    for x in videos:
        x.pop('exact_match', None)
        x.pop('inference_ms', None)
    train_inputs = {key(data[i][0]) for i in s['train']}
    train_targets = {key(data[i][1]) for i in s['train']}
    assert all(key(v['mms']) not in train_inputs for v in videos)
    assert all(key(x['source']) not in train_inputs and key(x['reference']) not in train_targets for x in cases)
    report = {'manual_sample_rows': random.Random(SEED+1).sample(s['test'], 30),
              'original_path': str(args.base), 'tuned_path': str(args.model),
              'beam_width': 4, 'token_limit': 72}
    if args.check_dictionary:
        from rhg_lexicon import training_terms
        entries, info = training_terms()
        terms = [{'id': i, 'source': src, 'reference': tgt}
                 for i, src, tgt in random.Random(SEED+3).sample(entries, 256)]
        words = Counter(w.casefold() for v in videos for w in v['mms'].split())
        video_words = [{'id': i, 'source': src, 'reference': tgt, 'count': words[src.casefold()]}
                       for i, src, tgt in entries if src.casefold() in words]
        report['combined_sha256'] = info['combined_sha256']
        report['video_tokens'] = sum(words.values())
        report['video_tokens_with_single_gloss'] = sum(x['count'] for x in video_words)
        report['video_input'] = str(args.video)
        term_keys = {key(src) for _, src, _ in entries}
        assert not any(key(v['mms']) in term_keys for v in videos)
    args.out.mkdir(parents=True, exist_ok=True)

    def save(name, obj):
        tmp = args.out / (name + '.partial')
        tmp.write_text(json.dumps(obj, indent=2, ensure_ascii=False)+'\n', encoding='utf8')
        tmp.replace(args.out / name)

    for label, path in [('original', args.base), ('tuned', args.model)]:
        tok, model = open_model(path)
        print(label, path, model.dtype, model.device, flush=True)
        start = perf_counter()
        for rows, field in [(cases, 'source'), (videos, 'mms')]:
            for n in range(0, len(rows), 120):
                subset = rows[n:n+120]
                output = decode(tok, model, [x[field] for x in subset])
                for row, text in zip(subset, output, strict=True):
                    row[label] = text
                print(label, field, min(n+len(subset), len(rows)), 'elapsed',
                      round(perf_counter()-start, 1), flush=True)
        report[label] = metrics([x[label] for x in cases], [x['reference'] for x in cases])
        if args.check_dictionary:
            for name, subset in [('seen_terms', terms), ('seen_video_words', video_words)]:
                outputs = decode(tok, model, [r['source'] for r in subset], limit=24)
                for r, text in zip(subset, outputs, strict=True):
                    r[label] = text
                report[label][name] = dict(count=len(subset), exact_folded=sum(
                    key(r[label]) == key(r['reference']) for r in subset))
        print(report[label], flush=True)
        del tok, model
        gc.collect()
        torch.cuda.empty_cache()
    save('test.json', cases)
    save('video.json', videos)
    if args.check_dictionary:
        save('term_recall.json', terms)
        save('video_word_recall.json', video_words)
    save('metrics.json', report)


if __name__ == '__main__':
    main()
