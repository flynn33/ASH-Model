# ARG-19 · Predictive value of the ASH constraint

[Roadmap](../ROADMAP.md#next-research-phases) · [Shared review rules](README.md#follow-up-studies)

**Open · Plan before the ARG-14 reveal.** Does adding one specified ASH rule improve recovery of an unseen stroke beyond what the same geometry already predicts?

## 1. Specify what changes

In the [constructed challenge](../studies/controls/README.md) both methods recovered 16 of 32 hidden strokes. In the damage tests, recovery of stored bit errors did not transfer to single-ray edits. Use intact corrected forms with known masked strokes for this experiment.

Name a frozen model, its upstream evidence and one switchable ASH restriction, such as requiring a translation learned from independent pairs to belong to the code. Specify how it acts on candidates using only available inputs. Neither generic binary occupancy nor a projection dimension alone identifies that restriction. If the rule never changes the set or ranking of predictions on diagnostic cases, report that the design cannot isolate its contribution.

## 2. Pair the predictors

Run the same predictor with and without the restriction. Keep the training families, visible segments, candidate generator, alignment, tuning budget, loss, tie policy and abstention rule fixed. Save the candidate list before filtering. Retain the nearest-training-form baseline from [ARG-14](ARG-14.md). Give every method the same cases, including cases where the restriction eliminates all candidates.

## 3. Lock answers and forecasts

Use the ARG-02 registration and an unopened, independently held ARG-14 challenge. Register the contrast before predictions. If prior answers informed the design, obtain new families. Keep the two ARG-14 submissions intact. Store the additional condition in this study's `forecasts.json` keyed by the same case IDs. Commit input digests, model versions, masks and all forecasts before the custodian releases the key. Never derive a candidate from the hidden target's state. Record gaps with unknown originals separately as unverified proposals.

## 4. Measure incremental value

Use ARG-14's one-to-one stroke matching and locked tolerance for every method. For each family, divide restricted-only wins minus unrestricted-only wins by the number of eligible cases. Count abstentions as non-recoveries and report coverage separately. Flag a family with no eligible cases as unscorable. Average the scorable family differences with equal weights. If none are scorable, report no estimate. Publish both-correct and both-wrong counts, ties, precision, recall, uncertainty and comparisons with the nearest-form baseline.

## 5. Review

Publish `contrast.md`, `candidate-traces.json`, `forecasts.json` and `paired-results.csv`. Recompute from the locked submissions. Reject a comparison that changes multiple model components or leaks answers. Report added value only when the registered improvement and coverage criteria hold. Report a loss, tie or insufficient precision explicitly. Shared ARG-14 targets yield one experiment with paired comparisons. A new version needs a fresh challenge.
