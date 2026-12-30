"""Offline Rohingya -> English experiment. Nothing here is a live translation path."""
import hashlib
import os
os.environ["HF_HUB_OFFLINE"] = "1"

import torch
from torch import nn
from torch.nn.utils.rnn import pad_sequence
from transformers import M2M100ForConditionalGeneration, M2M100Tokenizer

from rhg_lexicon import LAB

MODEL = LAB / "m2m100_418M"
DEST = LAB / "rhg-m2m-adapter"
WEIGHT_HASH = "d907ea45e4e4b9db163382a6674f6218b3c59566fe06d77f4055c208b4e87ed1"
SOURCE = 128104  # first unused embedding slot after all 100 original language IDs
RANK = 16


class LowRank(nn.Module):
    def __init__(self, frozen):
        super().__init__()
        self.linear = frozen
        self.down = nn.Linear(frozen.in_features, RANK, bias=False, device="cuda")
        self.up = nn.Linear(RANK, frozen.out_features, bias=False, device="cuda")
        nn.init.zeros_(self.up.weight)

    def forward(self, x):
        return self.linear(x) + self.up(self.down(x)) * 2.0


def open_adapter(folder=MODEL):
    if not torch.cuda.is_available() or not torch.cuda.is_bf16_supported():
        raise RuntimeError("This experiment requires a CUDA GPU with bfloat16 support")
    torch.set_num_threads(3)
    torch.cuda.set_per_process_memory_fraction(0.22)
    with (folder / "pytorch_model.bin").open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != WEIGHT_HASH:
            raise ValueError("Unexpected base weights")
    tok = M2M100Tokenizer.from_pretrained(folder, local_files_only=True)
    model = M2M100ForConditionalGeneration.from_pretrained(
        folder, dtype=torch.bfloat16, local_files_only=True, weights_only=True
    ).requires_grad_(False).to("cuda")
    tags = list(tok.lang_code_to_id.values())
    if len(tok) != SOURCE or max(tags) >= SOURCE or model.config.vocab_size <= SOURCE:
        raise ValueError("Rohingya marker would collide with an existing token")
    # No existing language is treated as Rohingya. Start from a mean marker.
    with torch.no_grad():
        emb = model.model.shared.weight
        emb[SOURCE].copy_(emb[tags].float().mean(0))
    for stack in (model.model.encoder, model.model.decoder):
        stack.layerdrop = 0
    for layer in model.model.encoder.layers:
        layer.self_attn.q_proj = LowRank(layer.self_attn.q_proj)
        layer.self_attn.v_proj = LowRank(layer.self_attn.v_proj)
        layer.fc2 = LowRank(layer.fc2)
    for layer in model.model.decoder.layers:
        layer.encoder_attn.q_proj = LowRank(layer.encoder_attn.q_proj)
        layer.encoder_attn.v_proj = LowRank(layer.encoder_attn.v_proj)
    return tok, model


def trainable(model):
    return {k:v for k,v in model.named_parameters() if v.requires_grad}


def encode(tok, sentences, source=True):
    tag = SOURCE if source else tok.get_lang_id("en")
    rows = tok(list(sentences), add_special_tokens=False, return_attention_mask=False)["input_ids"]
    return [torch.tensor([tag, *row, tok.eos_token_id]) for row in rows]


def inputs(rows, pad):
    ids = pad_sequence(rows, batch_first=True, padding_value=pad).to("cuda")
    return dict(input_ids=ids, attention_mask=ids.ne(pad).long())


@torch.inference_mode()
def decode(tok, model, texts, beams=1, limit=72, size=16):
    model.eval()
    result = [""] * len(texts)
    encoded = encode(tok, texts)
    order = sorted(range(len(texts)), key=lambda i: len(encoded[i]))
    for start in range(0, len(texts), size):
        ix = order[start:start + size]
        batch = inputs([encoded[i] for i in ix], tok.pad_token_id)
        with torch.autocast("cuda", dtype=torch.bfloat16):
            ids = model.generate(**batch, forced_bos_token_id=tok.get_lang_id("en"),
                                 num_beams=beams, max_new_tokens=limit,
                                 early_stopping=beams > 1, do_sample=False)
        for i, text in zip(ix, tok.batch_decode(ids, skip_special_tokens=True), strict=True):
            result[i] = text.strip()
    return result


def restore(model, path):
    from safetensors.torch import load_file
    values = load_file(path)
    params = trainable(model)
    if values.keys() != params.keys():
        raise ValueError("Incompatible adapter")
    with torch.no_grad():
        for key, p in params.items():
            if p.shape != values[key].shape:
                raise ValueError("Adapter shape mismatch")
            p.copy_(values[key])
