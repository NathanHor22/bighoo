# Sentence and spelling audit

The [screen](issues.json) checks 5,000 pairs for conflicting digits, digits inside words, a narrow set of small number words in English, identical sides and large length differences. Training also checks for conflicting targets. These are review flags. They cannot establish that other pairs are correct. For example, row 2823 has 1993 and 1933, whereas row 4491 uses a numeric quantity for a couple. All five flagged training rows are excluded from the new experiment. The 500 development rows and 500 test rows stay fixed, including flagged rows 4300 and 4508.

The [candidate spellings](spelling.json) come from the original MMS output. Each change requires a unique spelling from the retained 3,995 training sources after a proposed character conversion. This experiment examines accents, ñ, ç, c and missing apostrophes. Ambiguous conversions stay unchanged. No English translations influence the spelling rules and the app never uses the candidates. The only way to check these hypotheses linguistically is to compare them with verified transcriptions.

Run `python rhg_audit.py` with the pinned sentence kit, then `python -m unittest test_rhg_audit`. The [source and license information](../dictionary/README.md) applies to the new reports too.
