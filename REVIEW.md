# Independent listening review

This packet contains public speech samples for evaluation. There are 35 clips from the [flu video](video-results/review.md) and 131 from [two additional videos](rhg-results/additional/README.md). The clips total 11 minutes and 50 seconds. They come from one producer. Several clips discuss preventing abuse and exploitation.

The packet contains no model suggestions, captions or existing translations. The web page opens directly from disk without a server. Its content policy disables network connections. It does not send responses anywhere.

## Prepare a packet

Use the [research dependencies](requirements-research.txt) in the Windows environment described in the [adapter report](rhg-results/adapter/README.md). The speech setup downloads the original video files and the pinned speech models. Only the videos and their corresponding saved timestamps are needed to build the packet itself.

~~~powershell
python setup_research.py speech
python review_packet.py
~~~

The output is `D:\bighoo-lab\listening-review.zip` plus an extracted folder with the same name. To preserve an existing packet, choose a new folder with `--out`. Use the same packet for both reviewers.

## Reviewer instructions

1. Extract the whole ZIP. Open `index.html` from the extracted folder. Choose a unique reviewer code without a real name.
2. Listen independently and use the agreed Latin writing convention. Preserve questions, negation, names, quantities and uncertainty. Write what you hear without checking model output or subtitles.
3. Translate directly into English. Bahasa Melayu is optional. Mark unclear speech, incomplete boundaries and non-speech explicitly. Choose **Transcribed and translated** only when both required fields are complete.
4. Use **Export work** regularly and confirm the file downloaded before closing. Reload work with **Resume file**. The page holds unsaved work in memory. Keep downloaded JSON files private and outside Git.

## Reconcile two independent exports

~~~powershell
python review_packet.py --compare D:\bighoo-lab\first.json D:\bighoo-lab\second.json
~~~

The comparison checks the audio files, manifest and reviewer codes. It lists incomplete and disputed clips for adjudication. It computes word error rate only on matching, completed submissions with identical transcripts and translations after Unicode and whitespace normalization. Different valid translations can disagree, and two reviewers can make the same mistake. Identical submissions receive a separate flag for follow-up. No agreement yields a null score. The agreement subset can favor clear, short clips. It cannot establish overall ASR quality or field readiness.

The full evaluation still needs independent bilingual reviewers, resolution of disagreements, consented conversations from additional speakers and a speaker-separated holdout. No human reference has been claimed or automatically added to training.
