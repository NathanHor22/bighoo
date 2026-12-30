# Additional public speech replays

Both videos were kept out of training and model selection. English output is unverified and sometimes invents events. Keep it out of operational use. The JSON files contain machine-generated text from public educational material. No camera or microphone input was captured.

| Source by Bengal Creative Media | License | New segments | Review |
|---|---|---:|---|
| [Rohingya PSEA Animation](https://commons.wikimedia.org/wiki/File:Rohingya_PSEA_Animation_(w._Subtitles)_(1L_orFryEgM).webm) | [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) | [78](psea.json) | [15 subtitle checks](psea-checks.json) |
| [Fuwa edde bag](https://commons.wikimedia.org/wiki/File:Fuwa_edde_bag_(The_Boy_and_the_Tiger).webm) | [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) | [53](fable.json) | Unscored, no verified reference |

I checked the English subtitle visible at the midpoint of every fifth speech window of the first video against both English predictions. Neither preserved the full meaning at any of the 15 sampled points. At window 10, Razia gives no response, while the spelling variant substitutes a king. Window 35 retained a thank-you but lost the explicit assurance of safety. These are spot checks. A subtitle may not cover exactly the same speech as the selected window. The clips share a producer with the earlier video, so they cannot establish general performance across communities or recording conditions.

The changes to the licensed sources are audio extraction, resampling, segmentation, draft transcripts, proposed spellings, experimental translations and English caption paraphrases. No video, audio, model weights or private review submissions are in the repository.

## Reproduce

Follow the [training setup](../adapter/README.md) first and use the selected adapter. The commands below fetch verified video and speech model assets, run local voice detection and MMS with the Rohingya adapter, and translate the two transcript variants. Use a fresh output directory to avoid mixing experiments. Additional runs use BF16 recognition on CUDA and cap long windows at 18 seconds. The first video's saved baseline uses its original float32 recognition.

~~~powershell
python setup_research.py speech
python review_audio.py --out D:\bighoo-lab\more-speech
foreach ($clip in @("psea", "fable")) {
    python evaluate_adapter.py --adapter D:\bighoo-lab\replica --extra "D:\bighoo-lab\more-speech\$clip\asr.json" --out "D:\bighoo-lab\more-speech\$clip"
}
~~~

The recognizer is [MMS-1B-all](https://huggingface.co/facebook/mms-1b-all) and the detector is [Silero VAD](https://huggingface.co/onnx-community/silero-vad). Each model has its own terms. The model received only ASR text. The English comparison was prepared separately after inference.
