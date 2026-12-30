"""Offline inference for the experimental translation checkpoint."""
import os
from pathlib import Path

os.environ['HF_HUB_OFFLINE'] = '1'
import torch
from transformers import MarianMTModel, MarianTokenizer

LAB = Path('D:/bighoo-lab')
CHECKPOINT = LAB / 'rhg-en-stage2'
DEVICE = 'cuda' if torch.cuda.is_available() else 'cpu'


def open_model(path, training=False):
    tok = MarianTokenizer.from_pretrained(path, local_files_only=True)
    dtype = torch.float32 if training or DEVICE == 'cpu' else torch.float16
    net = MarianMTModel.from_pretrained(path, local_files_only=True, dtype=dtype)
    if net.config.pad_token_id != tok.pad_token_id or net.config.eos_token_id != tok.eos_token_id:
        raise RuntimeError('Wrong tokenizer for checkpoint')
    return tok, net.to(DEVICE).eval()


@torch.inference_mode()
def decode(tok, net, texts, beams=4, batch_size=24, limit=72):
    """Translate input strings without retrieval, supplied targets or captions."""
    net.eval()
    results = [''] * len(texts)
    order = sorted(range(len(texts)), key=lambda i: len(texts[i]))
    for start in range(0, len(order), batch_size):
        ids = order[start:start + batch_size]
        inp = tok([texts[i] for i in ids], padding=True, return_tensors='pt').to(net.device)
        with torch.autocast('cuda', dtype=torch.bfloat16,
                            enabled=net.device.type == 'cuda' and net.dtype == torch.float32):
            out = net.generate(**inp, do_sample=False, num_beams=beams,
                               max_new_tokens=limit, use_cache=True)
        for i, prediction in zip(ids, tok.batch_decode(out, skip_special_tokens=True), strict=True):
            results[i] = prediction.strip()
    return results


if __name__ == '__main__':
    import argparse
    p = argparse.ArgumentParser(description='Unverified Rohingya to English trial, offline only')
    p.add_argument('text', nargs='+')
    p.add_argument('--model', type=Path, default=CHECKPOINT)
    args = p.parse_args()
    print('UNVERIFIED EXPERIMENT. May invent or reverse the meaning.')
    tokenizer, model = open_model(args.model)
    for result in decode(tokenizer, model, args.text):
        print(result)
