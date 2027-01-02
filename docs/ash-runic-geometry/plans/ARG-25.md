# ARG-25 · Predict a missing direction

**After ARG-22 and ARG-23 · ASH comparison after ARG-24** · [Roadmap](../ROADMAP.md#next-research-phases) · [Replay rules](README.md#execution-contract)

**Question.** Can the visible angles of a connected drawing constrain an omitted direction? Does the frozen ASH relation improve that prediction on the same cases?

## 1. Define the challenge

Treat the eight published drawings as worked examples. Their coordinates have already been seen. Score a separate, finite challenge made from straight segments. Keep drawings related by a whole similarity or generated from the same underlying template in the same partition. Never count rescalings or reflections as additional cases.

Start with these two known checks.

- **Determined.** Three consecutive turns of a simple quadrilateral and its traversal sense determine the fourth by total turning. Mark this as a forced answer. It verifies the geometry baseline and stays outside the incremental score.
- **Ambiguous.** On the [five-branch frame](../studies/ARG-20/protocol.md#constructed-comparisons), allow each of the five directions at each attachment, with repetition. Hide a terminal branch. If the other four choices are independent of the hidden one, the same visible drawing admits all five candidates. The test must retain that ambiguity.

For the scored challenge, use connected chains with two or more turns. Generate families by repeating two-turn sequences, reversing a sequence, or allowing every turn independently. Before generation, record the turn alphabet as exact pairs, allowed path lengths, operation order, valid incidence rules, duplicate handling, weights and the entire template split. Include structures outside the repeated family. Publish the generator, partition rule and scoring rules before the evaluation. An independent verifier keeps the evaluation seed, actual split and key private, publishing a salted digest of the complete evaluation package before forecasts. Release the package and salt after the forecasts are locked.

## 2. Make masking meaningful

Remove a terminal segment while retaining its attachment and the visible direction used as a reference. Hide its tip, every incident sector revealing its direction, all derived vectors, the full shape's bounds, state, orbit and any identifying row order. Recompute features from visible geometry only. Use a common candidate set of directions expressed relative to the reference, with no length hints. In scored cases require a simple open chain with no extra contacts. A proposed direction at the exposed end must admit a positive extension without overlap, reversal or a new contact. Test this with exact line incidence and a sufficiently short extension. Encode the supporting line through the attachment. Its relation to another line is independent of the hidden tip. A valid direction must give the same feature word for every admissible extension or be marked ambiguous. Use no length estimates.

Group candidate directions related by a symmetry of the entire visible packet, preserving the attachment and reference. Count those classes consistently for all methods, including frequencies, ties and ceilings. Discard a class only for a declared geometric inconsistency. Record the reason.

Have an independent verifier group indistinguishable visible packets. For each group publish the number of distinct possible answers, their frequencies and the best possible single-answer score from those frequencies after unsealing. A predictor cannot distinguish equally weighted alternatives with identical inputs. Report the subset with more than one legal direction class separately. If geometry already forces every answer, the challenge has no room to demonstrate an improvement.

## 3. Pair the methods

| Method | Allowed information |
|---|---|
| Local baseline | Frequencies of turns at the same visible contact role in the development families |
| Linked geometry | The same evidence plus ordered path matches and closure constraints from ARG-21–23 |
| Linked geometry with ASH | The identical candidate list and geometric ranking, with only the frozen ASH rule added |

For linked geometry rank legal candidates by the frequency of the longest matching suffix of visible turns followed by that candidate in development paths. Match contact roles and apply the same path symmetries as ARG-22. Fall back to shorter suffixes and then the local baseline. Keep equal scores tied.

For the optional ASH arm, use an independently defined reference from the visible path alone. Select the unique development drawing with the longest matching visible suffix and roles. Require at least one matched turn. Abstain on the entire packet if the reference is absent or tied, or if the reference or any legal candidate lacks a unique ARG-24 word. Retain only candidates whose XOR difference from the reference is a nonzero ASH translation. Record identical words separately as collisions. Keep the original ranking among survivors and abstain on an empty set. Record every rejected candidate. The [fragment's own orbit](../studies/ARG-19/README.md) and the hidden answer cannot supply the reference. If no reference is justified or the rule never changes the decisions, record the ASH comparison as uninformative.

## 4. Freeze and score

Commit the masked inputs, ranked candidate sets, abstentions and forecasts before the verifier discloses the answer key. Compare exact directions up to the symmetries of the visible packet. Count unique correct answers over all eligible masks. Ties, incorrect answers and abstentions receive no unique-hit credit. Also report coverage, candidate-set size, how often the set contains the answer and how often a filter removes the true direction.

As a control repeat the ASH filter using each global relabeling from ARG-24. Keep the candidate sets, reference choices, scoring and partitions identical. If the canonical result is indistinguishable from relabelings, attribute no special role to the coordinate order. If ARG-24 had no informative contrast, label this arm exploratory.

Within each family compute the difference in unique-hit rate between linked and local, then between ASH and linked. Average paired differences with equal family weights. Show gains, losses, unchanged results and ceilings. Report a positive increment only for a strictly positive paired difference on the frozen challenge, alongside coverage and per-family results. Limit any conclusion to the tested generator. An empty eligible set has no score.

## 5. Release

Publish `generator.json`, `masked.json`, `forecasts.json`, `answers.json`, `scores.csv` and `report.md` in disclosure order. Include the unfiltered lists, rejected cases, identity checks, independent replay, exact inputs and any failure to separate models. Keep the geometry result usable on its own. A revision developed after seeing answers needs a new challenge.
