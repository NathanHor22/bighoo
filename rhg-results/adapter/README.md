# Rohingya to English with a multilingual adapter

**Rejected for live use.** The experiment finished six epochs and selected epoch 6 on development data. The larger model scored below the previous dictionary checkpoint on the same 500 written examples. Neither input format recovered a complete caption meaning on the original video.

| Measure | Earlier dictionary model | Adapted M2M100 |
|---|---:|---:|
| chrF++ | 38.01 | 33.41 |
| BLEU | 18.66 | 14.22 |
| Exact reference matches | 14/500 | 6/500 |
| Main meanings in the written sample | 7/29 | 3/29 |
| Original video caption meanings | 0/34 | 0/34 |

The 2,000 paired resamples gave a 95% interval of −5.85 to −3.44 for the change in chrF++ and −6.06 to −2.72 for BLEU. These are overlap scores on one written corpus. The intervals describe sampling variation across sentences and exclude training variability. Different models, training recipes and filtering prevent attributing changes to one factor.

## Evidence

[Held-out predictions](test.json) · [Video replay](video.json) · [Metrics](metrics.json) · [Training history](training.json) · [Review and hashes](review.json)

In the written file, `original` is the earlier dictionary-trained model and `tuned` is this adapter. I reviewed the same 30 test rows as before and excluded the disputed arithmetic pair 4508 from the meaning check only. I counted a match if the central action, participants, negation and essential details survived. Ambiguous or partial renderings count as misses. In row 454, failing to board a train leaves open whether the speaker actually missed it. In row 947 the broken phrasing makes who had trouble unclear. The adapter preserved the denial in row 778.

On the original [Bengal Creative Media clip](../../video-results/review.md), each model received only the saved Rohingya transcript of one window. I checked both outputs against the English caption summaries after inference, grouping 24 and 25 together. The [spelling experiment](../audit/README.md) changed 30 of 35 English outputs. Neither path retained the core meaning of any of the 34 groups. Around 00:49 a girl falls ill. The spelling variant instead invented a police killing. The original text also produced an invented death. No bilingual reviewer has checked this clip, and this experiment cannot isolate speech recognition errors.

## Method

The [M2M100 418M checkpoint](https://huggingface.co/facebook/m2m100_418M/tree/55c2e61bbf05dfb8d7abccdc3fae6fc8512fd636) uses a custom Rohingya source marker in unused embedding slot 128104, initialized from the mean of the model's language embeddings. English is the forced target language. Frozen base weights use BF16. Rank-16 low-rank updates train 2,555,904 parameters in the encoder and decoder cross-attention. We rotate the dictionary across three epochs, so all 10,407 terms appear twice. Every epoch includes all 3,995 screened training pairs with stochastic lowercase and punctuation variations. [Data, modifications and CC BY attributions](../dictionary/README.md) apply.

The baseline and each epoch used the same fixed subset of 128 development sentences for greedy selection. The score increased from 12.26 to 34.70. The final evaluations used four beams and up to 72 generated tokens. The test inputs were previously examined during earlier experiments. These results do not estimate accuracy on fresh conversations.

## Replay

On this Windows lab, use Python 3.12 and a BF16-capable CUDA GPU. Install PyTorch 2.8.0 from the CUDA 12.8 wheel index and [research dependencies](../../requirements-research.txt). The default lab path is `D:\bighoo-lab`. Run from the repository root. Network access is used by setup. Checkpoints and optimizer states stay outside Git. For tests alone, `python setup_research.py text` restores the small sentence bank.

~~~powershell
python setup_research.py train
python rhg_lexicon.py
python rhg_audit.py
python train_adapter.py --out D:\bighoo-lab\replica
python evaluate_adapter.py --adapter D:\bighoo-lab\replica --out D:\bighoo-lab\replica-eval
python -m unittest
~~~

Use `--resume` with the same training output folder and token budget to restore the last completed epoch after an interruption. Numerical results can vary across devices. New predictions require new meaning checks.
