# Rohingya to English · Desktop research checkpoint

**Keep this model out of live interpretation.** It produces fluent invented events and has not been validated by a fluent interpreter. It translates Latin-script text only. The desktop application still uses the existing exact-match behavior.

## Findings

The model improved on written sentence pairs. On 500 reserved inputs, the OPUS baseline scored 15.42 chrF++ and 0.37 BLEU. Fine-tuning raised these scores to 37.47 and 18.32. Exact English matches went from 0 to 14. These metrics measure overlap with one translation per input. They cannot establish the proportion of correct meanings.

On an assistant review of 30 randomly selected written examples, the tuned model retained the main meaning in five, partially matched two, missed 22 and disagreed with one questionable number pair. For example, it preserved a denial about doing anything but substituted teeth for fingerprints in another sentence.

On the 35 MMS transcripts of the 3-minute 29-second [Bengal Creative Media video](https://commons.wikimedia.org/wiki/File:Tandil_beyaram_fuk_ki%EF%BC%9F_-_Hygiene_Education_Against_the_Flu_(Rohingya_w._English_Subtitles).webm), neither checkpoint conveyed the central meaning in any of 34 English caption groups. The captions were reserved for assessment. English-only review cannot distinguish ASR errors from translation errors or verify a Rohingya transcript. This is one previously examined video.

## Training

The base model is OPUS-MT mul-eng, Marian transformer-big, release opusTCv20230926max50+bt+jhubc_transformer-big_2024-08-17, locally marked Apache-2.0. Original weights have SHA-256 `d239f43cba44e8c98d869442314a3f653641b6843b41d9ba03362a7a5da68917`. This checkpoint contains modified weights. It uses 239,265,792 parameters and the original SentencePiece vocabulary.

Data comes from [CLEAR Global / Translators without Borders, Gamayun kit5k](https://huggingface.co/datasets/CLEAR-Global/Gamayun-kits/blob/b80906d9440a93b70bb1d4f5b8cf7f9bfea2c8da/parallel/rhg-eng/kit5k.tsv). The English sentences originate from Tatoeba and were translated into Rohingya. The sentence kit and the video are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Training reversed the direction of the pairs, normalized Unicode and whitespace, and applied the formatting variation below. Prior overlap with OPUS pretraining is unknown.

Of 5,000 pairs, 4,000 trained the model, 500 were reserved for development and 500 for testing. The split used seed 741 and grouped source or target strings with RapidFuzz ratio at least 90 after removing non-alphanumerics, case and combining marks. Earlier pilot rows were reserved for development. The test has no matching normalized source or target in the training set. Similar semantics may still overlap.

Three completed epochs updated the transformer layers with the tied vocabulary weights frozen. After an interruption during epoch four, training restarted from the complete epoch-three checkpoint, reinitializing AdamW and keeping the English decoder fixed. During the seven new epochs, around one in three source strings was lowercased with commas and terminal punctuation removed. The highest development chrF++ on the same fixed sample of 128 of the 500 development sentences occurred at epoch seven of this stage. Development loss used all 500 development rows. Evaluation used the reserved test rows once for the primary comparison with four beams and a maximum of 72 new tokens. No reference lookup was used.

## Interpretation

Across written test inputs, replacing normal text with lowercase text without sentence punctuation reduced chrF++ to 35.51. Dropping asterisks, apostrophes and hyphens as well reduced it to 31.97. An exploratory character substitution on the video transcripts increased the count of whitespace-delimited tokens seen in training from 70 to 138 of 326, ignoring case. This is a literal spelling check. It failed to recover any full caption meaning. The conversion is unverified and excluded from the model.

The training references contained no standalone English occurrences of germ, germs, blanket, blankets or sneeze. The next useful data would be independent, consented utterances with verbatim Rohingya, actual ASR output and direct human English translations. Keep speakers and clips held out for testing. Use separate test material for any later work targeting this video's vocabulary.

## Evidence

- [English meaning review and timestamped video results](review.md)
- [Held-out metrics](evaluation/metrics.json) and [500 paired predictions](evaluation/test.json)
- [Raw video predictions](evaluation/video.json) and [format sensitivity](evaluation/format_check.json)
- [Split by TSV line number](split.json), [first training log](rhg-en-v2-train.json) and [resumed training log](rhg-en-stage2-train.json)

## Run locally

From the project root in PowerShell, use the existing Python 3.12 environment on D. The current checkpoint is in `D:\bighoo-lab\rhg-en-stage2`. It includes all seven Safetensors shards, tokenizer and configuration. The example below is held-out row 778.

~~~powershell
$py = 'D:\bighoo-lab\venv\Scripts\python.exe'
& $py .\rhg_model.py "Aa*ra kissu no'gorir."
& $py -m unittest -v
~~~

The experiment used PyTorch 2.8.0+cu128 on an RTX 3060, Transformers 4.57.6, SentencePiece 0.2.3, RapidFuzz 4.0.1 and SacreBLEU 2.6.0. The training recipe requires BF16 CUDA. Models and data load from local folders. For a fresh reproduction on this desktop, keep the original base and use new output directories. Running the code again can produce different scores.

~~~powershell
& $py .\rhg_data.py
& $py .\train_rhg.py --epochs 10 --stop-after 3 --out D:\bighoo-lab\replay-first
& $py .\train_rhg.py --base D:\bighoo-lab\replay-first --out D:\bighoo-lab\replay-final --epochs 7 --lr 0.000025 --encoder-only --variant
& $py .\evaluate_rhg.py --model D:\bighoo-lab\replay-final --out D:\bighoo-lab\replay-eval
~~~
