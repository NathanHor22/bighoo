# Bighoo desktop translation trial

**Research status** · The Rohingya models still invent events on recorded speech. The desktop application withholds unknown Rohingya text. No experimental model is connected to live audio.

## Latest experiment

1. The [data audit](rhg-results/audit/README.md) flagged five training pairs and produced a separate spelling experiment.
2. The [M2M100 adapter](rhg-results/adapter/README.md) trained on 3,995 screened sentence pairs and 10,407 dictionary entries. The earlier model performed better on held-out text. Neither version of the adapter replay recovered a complete meaning in the original 34 caption groups.
3. [Two additional public videos](rhg-results/additional/README.md) supplied 131 speech segments. One has 15 subtitle spot checks. The other has no verified English reference.
4. The [offline review packet](REVIEW.md) prepares 166 clips from all three videos. It hides model predictions so two independent reviewers can prepare references. Audio, weights, checkpoints and completed reviews stay outside the public repository.

For a source-only checkout, run `python setup_research.py text` to fetch the pinned sentence bank, then `python -m unittest`. Model training and audio replay have separate dependencies and local assets documented above.

## Desktop app

Double-click **Start desktop.cmd** on this Windows computer. The local models are installed. Choose Rohingya, Bangla or English. The English setting isolates the English-to-Malay step. Press **Translate** or Ctrl+Enter. Uncheck **Include Malay** to stop at English.

This is a text-only evaluation app. It does not access a microphone, camera, radio or cloud translation service. Use public examples or consented test sentences. Neither the model nor the reference data has been validated for police use. Use a qualified interpreter for any consequential communication.

## How to read a result

- **Rohingya** looks up one complete sentence in the Latin spelling used in CLEAR Global's Gamayun data. Browse in English or Rohingya. Whitespace and canonical Unicode are normalized. Punctuation, case, apostrophes and asterisks are significant. A match returns the published English reference and row number. Unknown or ambiguous inputs return no translation. There is no approximate matching. Exact lookup cannot interpret new sentences, and a successful text lookup does not prove recognition from speech.
- **Bangla** takes Bengali script. A local quantized Hy-MT2 1.8B model produces an English draft. If selected, a second pass translates the draft into Malay. Check each stage. Warnings about some pronouns, kinship terms and interpreter requests are simple word checks, not confidence estimates.
- **English** accepts a trusted intermediate text so that the Malay result can be inspected without a first-stage error. Every machine translation is a draft. Only fixed public evaluation cases are saved to the results file. The interactive app does not write conversations to a log.

## Desktop findings

The available [Hy-MT2 model](https://huggingface.co/tencent/Hy-MT2-1.8B-GGUF) lists Bengali, English and Malay. Rohingya is outside its stated support. This was a desktop CPU experiment using Q4_K_M, llama.cpp b13813, greedy decoding and one warmed model worker. It was not independently scored by native speakers.

Of 15 written Rohingya prompts, only row 3918 preserved the reference meaning directly. Giving up to five related examples from other rows did not change the count. The 15 inputs and their English references were excluded from the example pool. Any overlap with the model's original training data is unknown. The five earlier Tatoeba examples were already in this corpus. The exact lookup function was tested separately across 5,000 entries. This checks data retrieval only.

For the second leg, the test passed the original English references to the model. Test Malay phrasing with reviewers before use. For example, English "we" can lose the distinction between inclusive and exclusive Malay pronouns.

The 10 short Bangla prompts were composed for a smoke test and do not cover regional speech. The model added gender to a neutral pronoun, translated interpreter as translator, and added older-sibling status in a Malay translation. Median combined time was 898 ms for text input, excluding model startup, ASR, speech playback and connectivity. Exact outputs and timings can vary. See [the run](desktop-results.json). The failed raw output is included for diagnosis. It is never the live Rohingya fallback.

## Reproduce

Windows x64, Python 3.12 with Tk, and uv. The ignored .runtime directory holds a CPU model, the inference engine and a TSV. On a clean checkout, run the first command with network access. It verifies the model, data and engine archive before use.

~~~powershell
uv run --no-project --python 3.12 setup_desktop.py
uv run --no-project --offline --python 3.12 -m unittest -v
uv run --no-project --offline --python 3.12 evaluate.py
uv run --no-project --offline --python 3.12 desktop.py
~~~

The evaluation command replaces desktop-results.json. The inference process listens on an ephemeral loopback port with a per-session token, has no web UI, and exits when the app closes. The app only requires the standard library.

## Data and attribution

Rohingya and English test pairs come from [CLEAR Global / Translators without Borders, Gamayun kits](https://huggingface.co/datasets/CLEAR-Global/Gamayun-kits/blob/b80906d9440a93b70bb1d4f5b8cf7f9bfea2c8da/parallel/rhg-eng/kit5k.tsv), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The English originals are from Tatoeba through the core kit. The test file selects rows, normalizes whitespace and adds generated predictions and timings. Row numbers include the header. The dataset consists of English sentences translated into Rohingya. It is not a corpus of natural police encounters. The Hy-MT2 weights and llama.cpp keep their own licenses in .runtime.

## Local Rohingya fine-tuning trial

The [experiment and reproduction steps](rhg-results/README.md) cover a separate research model. Its [English meaning review](rhg-results/review.md) includes a random sample of written translations and every video caption group. Fine-tuning helped on text but failed the video check. The desktop app continues to use the exact phrase bank for Rohingya.

The [dictionary follow-up](rhg-results/dictionary/README.md) adds 10,407 filtered terms to the training sentences. The [video comparison](rhg-results/dictionary/video-review.md) shows where the model lost the meaning even when it could translate a word by itself. The joint checkpoint is for offline experiments only.

The [multilingual model comparison](rhg-results/translategemma/README.md) replays the same 35 speech windows with TranslateGemma 4B, TranslateGemma 12B and OPUS-MT Indic. None retained the central meaning in any of the 34 caption groups. The desktop app remains unchanged.

## Next experiment

Collect a new, consented set of spontaneous Rohingya utterances and Bangladeshi regional speech. Have fluent reviewers independently transcribe them and translate directly into both English and Malay. Reserve unseen speakers for testing. Score meaning changes, refusals, numbers, names and negation. First compare direct translation against the English route using human transcripts, then repeat with ASR transcripts. Only simplify or quantize the speech model after the complete pipeline meets agreed accuracy and latency targets.
