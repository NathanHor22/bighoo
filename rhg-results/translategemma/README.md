# Larger multilingual models on the Rohingya clip

**Keep all three candidates out of live interpretation.** On the same video, each missed all 34 caption meanings. At 01:01 the caption describes germs reaching a father’s hands when he touches his daughter’s face. TranslateGemma 12B invented the death of a child. At 03:04 the instruction to wash hands frequently with soap became a comment about good weather. The Indic model often repeated the input.

[Video review by timestamp](video-review.md) · [Written control review](written-review.md) · [Scores and file hashes](summary.json)

| Local model | Caption meanings preserved | Written meanings preserved | Median per window | 95th percentile |
|---|---:|---:|---:|---:|
| Earlier dictionary and sentence model | 0/34 | 7/29 | — | — |
| TranslateGemma 4B | 0/34 | 0/29 | 264 ms | 3,121 ms |
| TranslateGemma 12B | 0/34 | 0/29 | 3,402 ms | 9,818 ms |
| OPUS-MT Indic | 0/34 | 0/29 | 259 ms | 460 ms |

## How to read the comparison

I verified the [original video from Bengal Creative Media](https://commons.wikimedia.org/wiki/File:Tandil_beyaram_fuk_ki%EF%BC%9F_-_Hygiene_Education_Against_the_Flu_(Rohingya_w._English_Subtitles).webm) (CC BY 4.0) by SHA-256, decoded its audio and ran speech segmentation again. All 35 boundaries matched. I reused the identical text of the two previous MMS Rohingya recognition runs to hold the speech input constant. The subtitle covering windows 24 and 25 counts once. Each new model received one transcript at a time, without the video title, captions, past translations, dictionary hints or fine-tuning. The app still uses its original phrase bank.

The counts reflect my comparison of the English outputs with the existing English subtitle paraphrases. A pass required the central action, participants and material qualifications, including negation, with no conflicting event. Partial matches count as misses. No bilingual reviewer verified the audio. The sample is one previously examined educational video. Its results cannot establish a general accuracy rate or a word error rate.

I also supplied the same 30 previously sampled test sentences from the [CLEAR Global kit](https://huggingface.co/datasets/CLEAR-Global/Gamayun-kits/blob/b80906d9440a93b70bb1d4f5b8cf7f9bfea2c8da/parallel/rhg-eng/kit5k.tsv) without using speech recognition. As in the earlier review, I flagged row 4508 because of conflicting numbers and excluded it from all four scores. The three new models failed on the written examples too. Translation can therefore fail even without recognition errors. This test cannot quantify how much recognition contributed on the clip. That would require a verified Rohingya transcript of the same speech.

## What was tested

- TranslateGemma 4B and 12B in Q4_K_M format. [Table 5 of the technical report](https://arxiv.org/pdf/2601.09012#page=12) lists Latin-script Rohingya paired with English in both directions. The language maps in both downloaded templates lack this entry. I supplied the report's name and code `rhg-Latn` explicitly in the model's text prompt for both sizes. This is an experimental prompt. Both passed a simple French-to-English startup check. These results apply to the specific quantizations and prompt used here.
- [Helsinki-NLP OPUS-MT Indic to English](https://huggingface.co/Helsinki-NLP/opus-mt-tc-bible-big-inc-en) lists `rhg` as a source. I used the existing Marian decoder with four beams and a limit of 72 generated tokens.
- The earlier [dictionary and sentence checkpoint](../dictionary/README.md) was fine-tuned locally. The other three models used their downloaded weights unchanged. The comparison answers whether swapping the model helps immediately. It does not test how the larger models would perform after fine-tuning.

Times cover only serial translation of completed speech windows after a warm-up. They include the local request for TranslateGemma, exclude loading, audio capture, speech recognition and playback, and use the nearest rank for the 95th percentile. The RTX 3060 ran all 4B layers and 20 of the 12B layers, with the remainder on CPU. The Indic model used CUDA. Memory constraints and differences in generated length affect timing. The earlier run used batches, so no comparable per-window timing is available.

## Reproduce locally

The [runner](../../trial_translategemma.py) uses the existing lab environment and clip. Weights were checked against their published hashes. All inference is local. The exact prompts, timestamps, predictions and timings are in [4B](4b.json), [12B](12b.json) and [Indic](indic.json). Use a new output directory for a new run. The judgments in this directory apply only to the saved predictions.

| Asset | Location under D:\bighoo-lab |
|---|---|
| [llama.cpp b13813 Windows Vulkan x64](https://github.com/ggml-org/llama.cpp/releases/tag/b13813) | `vk-b13813\llama-server.exe` |
| [4B GGUF](https://huggingface.co/mradermacher/translategemma-4b-it-GGUF/tree/d37868f759d2f817a43d28dd80cf9f982ffa62fd) | `translategemma-4b-it.Q4_K_M.gguf` |
| [12B GGUF](https://huggingface.co/mradermacher/translategemma-12b-it-GGUF/tree/41d7c8aa650b26791225ad9d0597e674e680da96) | `translategemma-12b-it.Q4_K_M.gguf` |
| [Indic checkpoint and tokenizer](https://huggingface.co/Helsinki-NLP/opus-mt-tc-bible-big-inc-en/tree/2fac5d1ad0879d04edd0966f517e254f53c6fc66) | `opus-inc-en\` |

~~~powershell
$python = 'D:\bighoo-lab\venv\Scripts\python.exe'
& $python .\trial_translategemma.py 4 --gpu-layers 99 --out .\replay
& $python .\trial_translategemma.py 12 --gpu-layers 20 --out .\replay
& $python .\trial_translategemma.py indic --out .\replay
& $python -m unittest -v
~~~

The tests verify input alignment and saved evidence. New English outputs need a fresh meaning review before any scores can be assigned.
