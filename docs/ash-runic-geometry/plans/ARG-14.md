# ARG-14 · Predictive reconstruction

[All plans](README.md) · [Roadmap](../ROADMAP.md)

**Open research · plan validated**

Predict withheld geometry under a locked protocol and measure restoration separately from unseen-identity prediction.

A convincing reconstruction needs an unused target and a recorded prediction made before disclosure. Whole identities, variants and damaged strokes test different abilities.

**Requires** — [ARG-02](ARG-02.md) and the selected model

**Inputs** — ARG-02 registration, nominated model revision and fit evidence, ARG-01 reserved families and target custodian.

## Design decision

Keep the answer key outside the prediction workspace. Give the scorer the forecast revision before transferring the key. A deleted segment with a known original can be scored. A gap whose original form is unknown remains a proposed restoration. Never pool these two cases.

**Outside this phase** — Treating an unknown original as ground truth or revising a prediction after disclosure. Attributing historical intent without independent source evidence.

## Work and acceptance

The task order below follows the prerequisites in the ledger. Each numbered step owns one requirement. The commands are future checks. Write each named test with its stage and keep earlier checks passing. The paths start at the [phase workspace](README.md#execution-contract).

### 1. Register the challenge

Name the upstream phase, model revision, input fields, mask rule, comparison baseline and scoring tolerance. Separate intact originals with simulated damage, held-out variants and fully unseen identities.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-14/challenge.json`
- `repo/docs/ash-runic-geometry/studies/ARG-14/eligibility.csv`
- `repo/tools/runic/arg14.py`
- `repo/tests/runic/test_arg14.py`

**Acceptance**

- An unseen identity has no copies in training or tuning.
- The prediction view excludes target bits, labels that reveal answers and hidden segments.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg14.py::test_stage_1
```

### 2. Seal the test material

Have the custodian apply reproducible masks to intact drawings. Separate answer files from permissible observations and record hashes, timing and availability. Preserve true damage without an observed answer in a separate register.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-14/masked.json`
- `repo/docs/ash-runic-geometry/studies/ARG-14/custody.csv`
- `repo/tools/runic/arg14.py`
- `repo/tests/runic/test_arg14.py`

**Acceptance**

- Corrupting a mask or exposing an answer through metadata fails the release check.
- Uncertain originals are excluded from accuracy calculations.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg14.py::test_stage_2
```

### 3. Commit predictions

Run the frozen model and nearest-training-form baseline on identical inputs. Save predicted segments, coordinates, uncertainty, abstentions, model digest and per-target timestamp in an immutable revision before reveal.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-14/forecast.json`
- `repo/docs/ash-runic-geometry/studies/ARG-14/prediction-manifest.json`
- `repo/tools/runic/arg14.py`
- `repo/tests/runic/test_arg14.py`

**Acceptance**

- Each scheduled case has two outputs or explicit abstention codes.
- No evaluation proceeds without a verifiable pre-reveal revision.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg14.py::test_stage_3
```

### 4. Score and disclose

Match predicted and observed strokes one-to-one under the registered tolerance. Report precision, recall, exact match, coverage, ambiguity, paired uncertainty and misses. Separate real unknown restorations and flag every later revision.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-14/scores.csv`
- `repo/docs/ash-runic-geometry/studies/ARG-14/misses.csv`
- `repo/docs/ash-runic-geometry/studies/ARG-14/reconstruction.md`
- `repo/tools/runic/arg14.py`
- `repo/tests/runic/test_arg14.py`

**Acceptance**

- Empty predictions and empty references follow explicit scoring rules.
- Every published score can be reproduced from the sealed predictions and revealed answers.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg14.py::test_stage_4
```

### 5. Replay and release ARG-14

Recreate the phase outputs in a clean temporary directory. Compare all rows, rejection reasons and declared tolerances with the saved files. Record upstream commits, protocol, commands, input hashes, deviations and the supported conclusion. Write a release manifest and review note. Refresh the proof certificate from the checkout and independently compare the rebuilt certificate before handoff.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-14/release-manifest.json`
- `repo/docs/ash-runic-geometry/studies/ARG-14/review.md`
- `repo/tools/runic/arg14.py`
- `repo/tests/runic/test_arg14.py`
- `repo/proofs/computational-certificate.json`
- `repo/proofs/computational-certificate.md`

**Acceptance**

- Independent replay accounts for every ARG-14 case and flags a deliberately altered record.
- The finite baseline and repository certificate still agree with the checkout.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg14.py tests/test_local_verification.py::test_rebuilt_proof_matches_committed_certificate && python3.12 docs/ash-runic-geometry/verify_baseline.py
```

## Risks and response

| Risk | Likelihood / impact | Prevention | If observed |
|---|---|---|---|
| A derivative drawing leaks the target. | medium / high | Hold out whole families and all copies of an unseen identity. | Retire affected cases and use untouched objects. |
| A flexible alignment hides errors. | medium / medium | Freeze one-to-one matching and tolerances. | Report the preregistered result and separate later analysis. |
| Feedback changes the forecast. | low / high | Bind each prediction to its pre-reveal revision. | Archive the failure and require a new target for a revised model. |

## Verification and rollback

Start with a minimal valid case for each step, then inject a counterexample. In particular, test this failure mode — A derivative drawing leaks the target. Check each acceptance criterion against the saved rows and independently recompute the final totals. Missing evidence is an explicit outcome. A missing required check is a failed verification.

Withdraw the ARG-14 release and identify downstream runs by its input and output digests. Keep the failed run and diagnosis outside the candidate release. Restore only the phase-owned changes from the last accepted revision, refresh the certificate and rerun the baseline. Retire affected cases and use untouched objects. If a held-out answer was exposed, reserve new material for confirmation.

## Handoff

Submit the dated evidence and limitations for the [ARG-06 supplement register](ARG-06.md).
