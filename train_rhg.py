"""Fine-tune local OPUS-MT on 4k pairs. No retrieval, test decoding or video here."""
import argparse
import json
import math
from pathlib import Path
import random
from time import perf_counter

from rhg_data import load, SEED, RESULTS
from rhg_model import open_model, decode, LAB, DEVICE, torch
from sacrebleu.metrics import CHRF
from torch.nn.utils.rnn import pad_sequence


def batches(rows, pad, rng=None, max_rows=48, max_tokens=1600):
    # Bound both source and target token counts to stay within desktop VRAM.
    rows = list(rows)
    if rng:
        rng.shuffle(rows)
    rows.sort(key=lambda r: max(len(r[0]), len(r[1])))
    out, batch = [], []
    for x, y in rows:
        if batch and (len(batch) == max_rows or (len(batch)+1)*max(len(x), len(y)) > max_tokens):
            out.append(batch)
            batch = []
        batch.append((x, y))
    if batch:
        out.append(batch)
    if rng:
        rng.shuffle(out)
    for batch in out:
        xs, ys = zip(*batch)
        source = pad_sequence(xs, batch_first=True, padding_value=pad).to(DEVICE)
        targets = pad_sequence(ys, batch_first=True, padding_value=-100).to(DEVICE)
        yield dict(input_ids=source, attention_mask=source.ne(pad).long(), labels=targets), sum(map(len, ys))


def loss(net, inputs):
    with torch.autocast('cuda', dtype=torch.bfloat16):
        return net(**inputs, use_cache=False).loss


def lexical_batches(terms, steps, rng):
    """Assign each training term to one sentence update per epoch."""
    ordered = list(terms)
    rng.shuffle(ordered)
    ordered.sort(key=lambda row: len(row[0]))
    pieces = [ordered[i*len(terms)//steps:(i+1)*len(terms)//steps] for i in range(steps)]
    rng.shuffle(pieces)
    return pieces


@torch.inference_mode()
def validation(net, examples, pad):
    net.eval()
    cost = count = 0
    for batch, size in batches(examples, pad):
        cost += loss(net, batch).item() * size
        count += size
    return cost / count


def run():
    p = argparse.ArgumentParser()
    p.add_argument('--base', type=Path, default=LAB / 'base')
    p.add_argument('--out', type=Path, default=LAB / 'rhg-en-v2')
    p.add_argument('--epochs', type=int, default=10)
    p.add_argument('--stop-after', type=int,
                   help='Stop after this epoch without changing the planned learning-rate schedule.')
    p.add_argument('--lr', type=float, default=5e-5)
    p.add_argument('--patience', type=int, default=3)
    p.add_argument('--encoder-only', action='store_true',
                   help='Resume from saved weights with the English decoder fixed.')
    p.add_argument('--dictionary', action='store_true',
                   help='Mix the curated terms into every sentence update.')
    p.add_argument('--variant', action='store_true',
                   help='Sometimes omit casing and sentence punctuation on the source side.')
    args = p.parse_args()
    if args.epochs < 1 or (args.stop_after is not None and not 1 <= args.stop_after <= args.epochs):
        p.error('Expected 1 <= stop-after <= epochs')
    if DEVICE != 'cuda' or not torch.cuda.is_bf16_supported():
        raise RuntimeError('Training recipe requires a BF16-capable CUDA device')
    report_path = RESULTS / (args.out.name + '-train.json')
    if args.out.exists() or report_path.exists():
        raise FileExistsError('Choose a fresh output name to protect the existing run')
    data, split = load()
    torch.manual_seed(SEED)
    rng = random.Random(SEED)
    torch.set_num_threads(4)
    torch.set_float32_matmul_precision('high')
    tok, model = open_model(args.base, training=True)
    # Keep the tied vocabulary fixed. On this desktop, WDDM also charges
    # GPU allocations against the Windows commit limit.
    model.model.shared.weight.requires_grad_(False)
    if args.encoder_only or args.dictionary:
        model.model.decoder.requires_grad_(False)
    if args.dictionary and not args.encoder_only:
        # Allow the decoder to learn new source associations without relearning English.
        for layer in model.model.decoder.layers:
            layer.encoder_attn.requires_grad_(True)
            layer.encoder_attn_layer_norm.requires_grad_(True)
    print(torch.cuda.get_device_name(), sum(t.numel() for t in model.parameters()), 'parameters', flush=True)

    def encode(pairs, variant=False):
        src, tgt = zip(*pairs)
        if variant:
            src = [text.lower().strip(' .?!').replace(',', '') for text in src]
        enc = tok(list(src), text_target=list(tgt))
        return [(torch.tensor(x), torch.tensor(y)) for x, y in
                zip(enc['input_ids'], enc['labels'], strict=True)]

    sentences = [data[i] for i in split['train']]
    train, dev = encode(sentences), encode(data[i] for i in split['dev'])
    variants = encode(sentences, True) if args.variant else None
    variant_rng = random.Random(SEED+2)
    terms = None
    if args.dictionary:
        from rhg_lexicon import training_terms
        entries, dataset_info = training_terms()
        terms = encode((x, y) for _, x, y in entries)
        term_rng = random.Random(SEED+5)
        print('Joint run with', len(terms), 'dictionary terms and', len(train), 'sentences')
    # Fast generation check on a fixed random subset, independent of training batches.
    sample = random.Random(SEED).sample(split['dev'], 128)
    src, ref = zip(*(data[i] for i in sample))
    metric = CHRF(word_order=2)
    limits = dict(max_rows=40, max_tokens=1250) if terms else {}
    steps = sum(1 for _ in batches(train, tok.pad_token_id, **limits))
    total = args.epochs * steps
    warm = min(50, total // 10)
    params = [p for p in model.parameters() if p.requires_grad]
    optimizer = torch.optim.AdamW(params, lr=args.lr, betas=(0.9, 0.98),
                                  weight_decay=0.01, fused=True)
    log = {'seed': SEED, 'lr': args.lr, 'epochs_limit': args.epochs, 'warmup': warm,
           'base': str(args.base), 'output': str(args.out), 'dev_sample': sample,
           'train_rows': len(train), 'dev_rows': len(dev), 'steps_per_epoch': steps,
           'trainable': sum(p.numel() for p in params), 'history': [],
           'encoder_only': args.encoder_only, 'variant': args.variant}
    if terms:
        log.update(dataset=dataset_info, dictionary_weight=0.35,
                   selection='Best development chrF++ among joint checkpoints')
    start = perf_counter()
    log['base_dev_loss'] = validation(model, dev, tok.pad_token_id)
    log['base_dev_chrfpp_128'] = metric.corpus_score(
        decode(tok, model, src, beams=1, batch_size=32, limit=64), [ref]).score
    print('Initial development loss', log['base_dev_loss'], 'steps per epoch', steps, flush=True)
    best, best_epoch, step = log['base_dev_chrfpp_128'], 0, 0
    print('Initial dev chrF++', best, flush=True)
    if terms:
        # Keep a distinct joint candidate to test even if the original wins.
        best = -1
    log['best_epoch'] = 0
    args.out.mkdir(parents=True)
    tok.save_pretrained(args.out)
    for epoch in range(1, (args.stop_after or args.epochs)+1):
        epoch_start = perf_counter()
        model.train()
        cost = count = 0
        rows = train if not variants else [
            alt if variant_rng.random() < 0.33 else orig
            for orig, alt in zip(train, variants, strict=True)]
        if terms:
            num_batches = sum(1 for _ in batches(rows, tok.pad_token_id, **limits))
            grouped = lexical_batches(terms, num_batches, term_rng)
            lex_cost = lex_count = 0
        for i, (batch, size) in enumerate(batches(rows, tok.pad_token_id, rng, **limits), 1):
            step += 1
            phase = min(1, max(0, (step - warm) / (total - warm)))
            lr = args.lr * min(step/max(1, warm), 0.55+0.45*math.cos(math.pi*phase))
            optimizer.param_groups[0]['lr'] = lr
            optimizer.zero_grad(set_to_none=True)
            value = loss(model, batch)
            if terms:
                (0.65 * value).backward()
                group = grouped[i-1]
                n_tokens = sum(len(y) for _, y in group)
                for lex_batch, tokens in batches(group, tok.pad_token_id, max_rows=96,
                                                 max_tokens=1100):
                    term_loss = loss(model, lex_batch)
                    (0.35 * tokens / n_tokens * term_loss).backward()
                    lex_cost += term_loss.item() * tokens
                    lex_count += tokens
            else:
                value.backward()
            torch.nn.utils.clip_grad_norm_(params, 1.0, error_if_nonfinite=True)
            optimizer.step()
            cost += value.item() * size
            count += size
            if i == 1 or i % 30 == 0:
                print(f'epoch {epoch} step {i}/{steps} loss {cost/count:.3f} '
                      f'elapsed {perf_counter()-epoch_start:.1f}s', flush=True)
        optimizer.zero_grad(set_to_none=True)
        dev_loss = validation(model, dev, tok.pad_token_id)
        pred = decode(tok, model, src, beams=1, batch_size=32, limit=64)
        score = metric.corpus_score(pred, [ref]).score
        result = dict(epoch=epoch, train_loss=cost/count, dev_loss=dev_loss,
                      dev_chrfpp_128=score, elapsed_s=round(perf_counter()-start, 2),
                      peak_gib=round(torch.cuda.max_memory_allocated()/2**30, 2))
        if terms:
            assert i == num_batches and lex_count == sum(len(y) for _, y in terms)
            result.update(term_loss=lex_cost/lex_count, steps=i)
        print(result, flush=True)
        log['history'].append(result)
        if score > best:
            best, best_epoch = score, epoch
            torch.cuda.empty_cache()
            model.save_pretrained(args.out, safe_serialization=True, max_shard_size='125MB')
            log['best_epoch'] = epoch
            print('Saved epoch', epoch, flush=True)
        report_path.write_text(json.dumps(log, indent=2)+'\n', encoding='utf8')
        if epoch-best_epoch >= args.patience:
            break
    print('Finished. Best epoch', best_epoch, flush=True)


if __name__ == '__main__':
    run()
