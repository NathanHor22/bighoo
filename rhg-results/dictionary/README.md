# Rohingya → English with dictionary supervision

**Research use only. Keep this checkpoint out of live interpretation.** The dictionary helped with isolated terms. Both models missed the central meaning in all 34 video caption groups. At 01:27, the video describes germs spreading via clothing and blankets, while the new output invents a criminal offence.

## Matched comparison

| Check | Prior sentence model | Dictionary + sentences |
|---|---:|---:|
| chrF++ on 500 reserved pairs | 37.47 | 38.01 |
| BLEU on those pairs | 18.32 | 18.66 |
| Verbatim English matches | 14/500 | 14/500 |
| Exact recall of 256 sampled training terms | 5/256 | 70/256 |
| Exact recall of 18 training terms found as standalone words in the video | 0/18 | 10/18 |
| Complete caption meanings preserved in assistant review | 0/34 | 0/34 |

The 256 entries were sampled with seed 744. Both recall checks tested words or short dictionary expressions individually. They are memory checks on material seen by the joint model. Comparison ignores case, punctuation, spaces and accents. A valid synonym can miss a match, and a dictionary gloss may be inappropriate in a sentence.

chrF++ and BLEU measure similarity to a written reference. The paired 95% bootstrap intervals for the changes were −0.32 to +1.41 chrF++ points and −0.89 to +1.38 BLEU points. Both include zero. These intervals cover sampling variability across these 500 sentence pairs, with 2,000 resamples using seed 741. They do not measure differences between training seeds. Extra training and the change in trainable layers also affect this comparison, so the score changes cannot be attributed to the dictionary alone.

## What was trained

The local Marian OPUS-MT mul-eng model has 239,265,792 parameters. It was previously fine-tuned on 4,000 written Rohingya–English pairs. This run started from that sentence-only checkpoint, retained the original 500 development and 500 test pairs, and trained again on the 4,000 sentences and 10,407 terms. The sentence kit contains English originals from Tatoeba translated into Rohingya. Unknown overlap with the original OPUS pretraining remains possible.

Of 15,926 dictionary rows, 5,401 had multiple glosses for the same case-folded source, 113 were excluded by format or length, four were duplicates and one resembled a full reserved sentence. The filter removes any complete source or target at least 90% similar to a corresponding side of a development or test pair under the same RapidFuzz character comparison as the original split. Individual words may overlap with test sentences. Original spellings, including accents, were preserved for training. Filtering cannot certify that each entry is correct. For example, the source lists “fuk” under both “east” and “insect”, so that form was excluded.

Seven epochs updated the encoder and decoder cross-attention, with tied vocabulary and other decoder parameters frozen. Every update mixed 65% sentence loss and 35% dictionary loss. Each epoch used every retained term once and randomly lowercased and removed some punctuation on about a third of sentence inputs. The best joint checkpoint was epoch 4, selected on a fixed 128-item development subset by greedy chrF++. All 500 development pairs contributed to the separate validation loss. The final comparison used the same beam width of four for both checkpoints. No test references, subtitles, lookups or video predictions were supplied to either model for decoding.

## Audio check and limits

The [Bengal Creative Media video](https://commons.wikimedia.org/wiki/File:Tandil_beyaram_fuk_ki%EF%BC%9F_-_Hygiene_Education_Against_the_Flu_(Rohingya_w._English_Subtitles).webm) was reprocessed locally with MMS forced to Rohingya. All 35 segment boundaries and transcripts were identical to the prior run. A single caption covers two segments. English review required the central action, participants and critical qualifications to survive without conflicting or invented events. This reuses one previously examined clip. Without a verbatim Rohingya reference, the review cannot assign errors to recognition or translation individually. A qualified bilingual reviewer has not verified the results.

The next useful data would be connected speech with a verbatim source transcript and independent English translation. Test the human transcript and the ASR transcript separately, with unseen speakers and videos reserved for evaluation.

## Attribution

- [CLEAR Global / Translators without Borders, Gamayun Rohingya–English kit5k](https://huggingface.co/datasets/CLEAR-Global/Gamayun-kits/blob/b80906d9440a93b70bb1d4f5b8cf7f9bfea2c8da/parallel/rhg-eng/kit5k.tsv)
- [RohingyaLanguage.org, Rohingyalish–Hanifi–English dictionary](https://huggingface.co/datasets/rohingyalanguage/rohingya-hanifi-rohingyalish-english/tree/5cd3344bd0653835af3fc53ad759852aae94f058)
- Both datasets and the video are [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes include filtering, selection of Latin-script source text, normalization, reversal of translation direction, caption summaries and model predictions.
- The local OPUS-MT base is marked Apache-2.0 in its model card, release opusTCv20230926max50+bt+jhubc_transformer-big_2024-08-17. These are modified weights. The separate MMS ASR checkpoint is outside this model directory.

## Files and reproduction

[Timestamped review](video-review.md) · [Per-caption judgments](caption_review.json) · [500 before/after outputs](test.json) · [Dictionary sample](term_recall.json) · [Data counts](dataset.json) · [Training history](../rhg-en-lex1-train.json) · [Scores](metrics.json) · [Paired intervals](paired.json)

The checkpoint is in `D:\bighoo-lab\rhg-en-lex1`. The local training TSV is `D:\bighoo-lab\rhg-joint.tsv`. Its two kinds of IDs refer to original sentence TSV lines and dictionary entry IDs. In the JSON comparisons, `original` is the previous sentence-only checkpoint, and `tuned` is the dictionary checkpoint.

The following PowerShell commands reproduce the experiment into fresh model and evaluation folders using this machine's existing local dependencies. Run in the project root.

~~~powershell
$lab = 'D:\bighoo-lab'
$py = Join-Path $lab 'venv\Scripts\python.exe'
& $py rhg_lexicon.py
& $py train_rhg.py --base "$lab\rhg-en-stage2" --out "$lab\lex-replay" --dictionary --variant --lr 0.00003 --epochs 7 --patience 3
& $py video_trial.py mms --out "$lab\lex-replay-eval"
& $py evaluate_rhg.py --base "$lab\rhg-en-stage2" --model "$lab\lex-replay" --out "$lab\lex-replay-eval" --video "$lab\lex-replay-eval\mms.json" --check-dictionary
~~~

The paired interval script reads the saved comparison in this folder. The 13 project tests can be run with `& $py -m unittest -v`.
