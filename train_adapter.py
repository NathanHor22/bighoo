"""Train LoRA weights on screened sentence pairs and rotating dictionary subsets."""
import argparse
import json
import math
import random
import time
from pathlib import Path
from sacrebleu.metrics import CHRF
from safetensors.torch import save_file

from torch.nn.utils.rnn import pad_sequence
from rhg_adapter import (DEST, RANK, SOURCE, WEIGHT_HASH, decode, encode, inputs,
                         open_adapter, torch, trainable)
from rhg_audit import training_ids
from rhg_data import load, SEED
from rhg_lexicon import training_terms
from transformers.models.m2m_100.modeling_m2m_100 import shift_tokens_right

EPOCHS = 6
LR = 0.0006


def make_batches(pairs, epoch, max_tokens):
    rng = random.Random(SEED + epoch)
    rows = list(pairs)
    rng.shuffle(rows)
    rows.sort(key=lambda r:max(len(r[0]), len(r[1])))
    result, part = [], []
    for row in rows:
        width = max(len(row[0]), len(row[1]))
        if part and (len(part) >= 48 or (len(part)+1)*width > max_tokens):
            result.append(part)
            part = []
        part.append(row)
    if part:
        result.append(part)
    rng.shuffle(result)
    return result


def loss(model, rows, pad):
    x, y = zip(*rows)
    labels = pad_sequence(y, batch_first=True, padding_value=-100).to("cuda")
    source = inputs(x, pad)
    decoder = shift_tokens_right(labels, pad, model.config.decoder_start_token_id)
    with torch.autocast("cuda", dtype=torch.bfloat16):
        hidden = model.model(**source, decoder_input_ids=decoder, use_cache=False).last_hidden_state
        # English prefix is forced at decoding. Train only on English content and EOS.
        labels[:, 0] = -100
        keep = labels.ne(-100)
        logits = model.lm_head(hidden[keep])
        return torch.nn.functional.cross_entropy(logits, labels[keep])


def run(out, budget, resume):
    if out.exists() and any(out.iterdir()) and not resume:
        raise FileExistsError("Use --resume or choose a new --out")
    torch.manual_seed(SEED)
    data, split = load()
    ids = training_ids(data, split)
    terms, info = training_terms()
    random.Random(SEED + 2).shuffle(terms)
    sample = random.Random(SEED).sample(split["dev"], 128)
    src, refs = zip(*(data[i] for i in sample))
    tok, model = open_adapter()
    params = trainable(model)
    print("Ready", len(ids), "pairs,", len(terms), "terms,",
          sum(p.numel() for p in params.values()), "trainable parameters", flush=True)
    def prepare(pairs):
        x,y = zip(*pairs)
        return list(zip(encode(tok, x), encode(tok, y, False), strict=True))

    train = prepare([data[i] for i in ids])
    noisy = prepare([(data[i][0].lower().strip(" .!?").replace(",", ""), data[i][1]) for i in ids])
    lex = prepare([(x,y) for _,x,y in terms])
    metric = CHRF(word_order=2)
    def evaluate():
        pred = decode(tok, model, src, limit=64, size=24)
        return round(metric.corpus_score(pred, [refs]).score, 4)

    opt = torch.optim.AdamW(params.values(), lr=LR, fused=True, betas=(.9, .98))
    config = dict(seed=SEED, rank=RANK, marker=SOURCE, weight_hash=WEIGHT_HASH, dataset=info,
                  train_sentences=len(ids), training_rows=ids, dev_rows=sample, epochs=EPOCHS,
                  token_budget=budget, lr=LR, trainable=sum(p.numel() for p in params.values()))
    if resume:
        state = torch.load(out/"last.pt", map_location="cpu", weights_only=True)
        report = state["report"]
        if report["config"] != config:
            raise ValueError("Cannot resume with changed configuration")
        with torch.no_grad():
            for name,p in params.items():
                p.copy_(state["weights"][name])
        opt.load_state_dict(state["optimizer"])
        torch.set_rng_state(state["cpu_rng"])
        torch.cuda.set_rng_state(state["gpu_rng"])
        del state
    else:
        report = dict(config=config, initial_dev_chrf=evaluate(), history=[], best_epoch=None)
        out.mkdir(parents=True, exist_ok=True)
        print("Initial development chrF++", report["initial_dev_chrf"], flush=True)
    for e in range(len(report["history"]), EPOCHS):
        start = time.perf_counter()
        model.train()
        rng = random.Random(SEED + 100 + e)
        # All retained sentences every epoch. Each dictionary term twice in six epochs.
        rows = [noisy[i] if rng.random() < .33 else row for i, row in enumerate(train)]
        subset = lex[e%3::3]
        batches = make_batches(rows + subset, e, budget)
        total = 0.0
        for step, batch in enumerate(batches, 1):
            phase = (e + step/len(batches))/EPOCHS
            opt.param_groups[0]["lr"] = LR * min(phase/.07, .55+.45*math.cos(phase*math.pi))
            opt.zero_grad(set_to_none=True)
            cost = loss(model, batch, tok.pad_token_id)
            cost.backward()
            torch.nn.utils.clip_grad_norm_(params.values(), 1.0, error_if_nonfinite=True)
            opt.step()
            total += cost.item()
            if step == 1 or step % 60 == 0:
                print(e+1, step, "/", len(batches), round(total/step,3),
                      round(time.perf_counter()-start,1), "s",
                      round(torch.cuda.max_memory_allocated()/2**30,2), "GiB", flush=True)
        opt.zero_grad(set_to_none=True)
        torch.cuda.empty_cache()
        score = evaluate()
        row = dict(epoch=e+1, steps=len(batches), terms=len(subset), mean_batch_loss=total/len(batches),
                   dev_chrf=score, seconds=round(time.perf_counter()-start,1),
                   peak_gib=round(torch.cuda.max_memory_allocated()/2**30,2))
        print(row, flush=True)
        weights = {k:p.detach().cpu() for k,p in params.items()}
        if score > max((v["dev_chrf"] for v in report["history"]), default=-1):
            save_file(weights, out/f"epoch-{e+1}.safetensors")
            report["best_epoch"] = e+1
        report["history"].append(row)
        torch.save(dict(weights=weights, optimizer=opt.state_dict(), report=report,
                        cpu_rng=torch.get_rng_state(), gpu_rng=torch.cuda.get_rng_state()), out/"next.pt")
        (out/"next.pt").replace(out/"last.pt")
        (out/"report.json").write_bytes((json.dumps(report,indent=2)+"\n").encode())
    print("Completed. Selected epoch", report["best_epoch"])


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, default=DEST)
    p.add_argument("--resume", action="store_true")
    p.add_argument("--budget", type=int, default=480)
    args = p.parse_args()
    run(args.out, args.budget, args.resume)
