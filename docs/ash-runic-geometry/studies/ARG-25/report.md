# ARG-25 · Can a missing direction be predicted?

**The ordered method gave seven unique correct answers in 61 constructed cases. Six were guaranteed once it chose any single direction on six fully balanced sets. The ASH filter abstained throughout.** This challenge provides little evidence that the method generalizes.

[Protocol](protocol.md) · [Masked inputs](masked.json) · [Forecasts](forecasts.json) · [Released key](answers.json) · [Full scores](scores.csv) · [Individual decisions](decisions.csv) · [All 5,040 orders](orders.csv) · [Summary](summary.json)

## How to read the score

Each case hides the last of four turns. Each method can pick one direction, tie or abstain. Only a single correct choice earns a point. The last column gives the largest possible number of correct guesses for a method making one choice per distinct visible input, with perfect knowledge of the frequencies.

| Family | Cases | Local | Ordered | Ordered + ASH | Maximum |
|---|---:|---:|---:|---:|---:|
| repeat | 6 | 0 | 0 | 0 | 6 |
| reverse | 7 | 0 | 1 | 0 | 7 |
| independent | 48 | 0 | 6 | 0 | 8 |
| **Total** | **61** | **0** | **7** | **0** | **21** |

Weighting families equally gives 0%, 8.93% and 0%. The paired increments are +5/56 and −5/56. The ordered method gains seven, loses zero and leaves 54 unchanged. Adding the filter loses seven and leaves 54 unchanged. The prespecified score improves over the local baseline. It measures the ability to break ties as well as accuracy.

- **Local frequencies** tie on two opposite-sense turns for every case. The answer is in that pair 18 times. All directions have mirror partners of equal frequency because the development counts include whole reflections. A unique local prediction is impossible under this rule.
- **Ordered geometry** chooses one direction on 45 cases, of which seven succeed. Its other 16 cases are ties. Its top set contains the truth 12 times. Of the 13 repeated or reversed sequences, only one is uniquely correct.
- **Independent endings** use eight visible chains with all six completions each. Any method picking one answer on each of those eight chains scores exactly eight of 48. The ordered method picks one on six chains and ties on two. The six hits therefore provide no evidence of a learned preference.
- **ASH** is exploratory because [ARG-24](../ARG-24/limitations.md) has no informative contrast. Twenty of 21 visible chains lack a unique development reference. For the remaining chain, (3, 2, 3), one candidate repeats the reference word and the others differ in just one or two of the first seven bits. The true continuation, 2, is filtered out. No candidate survives any of the 5,040 orders. All score equally. No ASH advantage is established.

All 21 visible packets admit six legal directions. Eight have multiple distinct observed answers. The ceiling with equal family weights is 13/18, compared with 21/61 when weighting individual cases equally. A ceiling computed after unsealing describes ambiguity. It is unavailable to the predictor.

## Controls and replay

The fixed loop at 22 recovers its fourth turn by the full-turn identity. Every one of 625 four-branch prefixes accepts five terminal directions on the independent frame. Both controls stay outside the score. No corrected drawing enters the challenge.

The [generator](generator.json) fixes the finite alphabet, template partition, deduplication and weights. The six signed integers encode turns relative to the incoming segment. Every bend is noncollinear. Fixing the attachment fixes traversal, and the sign of the first turn fixes reflection. A shorter admissible extension keeps its line, angle and incidence. Scaling, translating and rotating preserve all relative angles. A global reflection reverses all signs together. Reversing the edge descriptions or suppressing a straight subdivision preserves the normalized sequence.

The [sealed input commit](https://github.com/flynn33/ASH-Model/commit/a575f0516f31eec807b4fe54e3fd546eaaf8e41e) included the [salted digest](commitment.json). The [forecast commit](https://github.com/flynn33/ASH-Model/commit/1d2c6904e2ee7b807e7ab37665feb0360b49c5a8) preceded key disclosure. An independent machine verifier kept the key. The generator was public, so a recognizable pattern could suggest an ending. Only registered frequency windows, roles and candidate states enter forecasts.

Candidate lists follow the alphabet in the forecasts file. Counts retain all four path actions with multiplicity. Local scores use every turn in the development set. Ordered scores use the longest visible suffix with a following turn in those paths. An empty ASH list means abstention. The decision file distinguishes a missing reference from rejection of the true answer by the filter via the last column. See the forecasts for individual rejection reasons.

With the source package installed or PYTHONPATH set to src, run `python3.12 -m tools.runic.geometry.arg25 --check` or `--rebuild NEW_DIRECTORY`. The replay regenerates the challenge from the released seed and salt, checks the locked predictions byte for byte, and independently recomputes the scores using backward matching and parity equations. A new predictor needs a fresh test set.
