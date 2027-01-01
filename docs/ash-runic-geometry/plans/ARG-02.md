# ARG-02 · Frozen feature map and study protocol

[All plans](README.md) · [Roadmap](../ROADMAP.md)

**Open research · plan validated**

Freeze a reproducible geometry-only encoding and the decision rules for subsequent experiments.

The atlas contains multiple plausible forms. Choosing features after inspecting pair outcomes would invalidate the primary comparison.

**Requires** — [ARG-01](ARG-01.md)

**Inputs** — ARG-01 atlas.json, readings.json, splits.csv, control-pool.csv and review.csv.

## Design decision

For each measured feature publish a decision table with an ordinary example, a boundary case and a rejection. Report coverage per supported identity and per observed form. Distinguish pairs that collide from the number of identities involved. Prior access to an outcome disqualifies that observation from fresh confirmation.

**Outside this phase** — Using meanings, group order or orbit outcomes to tune features. Attributing historical intent without independent source evidence.

## Work and acceptance

The task order below follows the prerequisites in the ledger. Each numbered step owns one requirement. The commands are future checks. Write each named test with its stage and keep earlier checks passing. The paths start at the [phase workspace](README.md#execution-contract).

### 1. Define the eight measurements

For each feature document its geometric predicate, units, orientation, tie handling and examples. Justify the position-eight feature independently of results. Derive the ninth bit by parity and allow explicit failure.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-02/encoding-v1.json`
- `repo/docs/ash-runic-geometry/studies/ARG-02/feature-examples.json`
- `repo/tools/runic/arg02.py`
- `repo/tests/runic/test_arg02.py`

**Acceptance**

- All 256 payloads extend to even states and feature 8 remains observable.
- Ambiguity and reflection fixtures follow declared rules or yield a reason for rejection.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg02.py::test_stage_1
```

### 2. Predeclare measurement limits

Set coverage, collision and reconstruction tolerances from intended use and source precision before calculating quality. Define denominators, duplicate policy, controls and how failure changes eligibility.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-02/protocol-v1.md`
- `repo/docs/ash-runic-geometry/studies/ARG-02/thresholds.json`
- `repo/tools/runic/arg02.py`
- `repo/tests/runic/test_arg02.py`

**Acceptance**

- Thresholds have units, signed rationale and a dated version before quality scoring.
- Boundary fixtures cover equality, missing data and an empty denominator.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg02.py::test_stage_2
```

### 3. Audit representation blind

Encode both sets of readings with identity metadata masked. Compare states, rejection reasons, collisions and reconstruction loss against the frozen rules. Keep the complete disagreement table.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-02/quality.csv`
- `repo/docs/ash-runic-geometry/studies/ARG-02/disagreements.csv`
- `repo/tools/runic/arg02.py`
- `repo/tests/runic/test_arg02.py`

**Acceptance**

- A duplicate state counts as a collision between identities.
- Failed limits prevent confirmatory use and require a new version with fresh observations.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg02.py::test_stage_3
```

### 4. Lock the study design

Hash the map, exclusions, selected IDs, controls and split assignments. Specify the primary pair count, global permutation scheme, tie rule, families of additional tests and error control. Commit before outcome access.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-02/registration.json`
- `repo/docs/ash-runic-geometry/studies/ARG-02/inputs.sha256`
- `repo/tools/runic/arg02.py`
- `repo/tests/runic/test_arg02.py`

**Acceptance**

- A changed split or feature definition invalidates the registration.
- The record distinguishes primary, exploratory and independent confirmation samples.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg02.py::test_stage_4
```

### 5. Replay and release ARG-02

Recreate the phase outputs in a clean temporary directory. Compare all rows, rejection reasons and declared tolerances with the saved files. Record upstream commits, protocol, commands, input hashes, deviations and the supported conclusion. Write a release manifest and review note. Refresh the proof certificate from the checkout and independently compare the rebuilt certificate before handoff.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-02/release-manifest.json`
- `repo/docs/ash-runic-geometry/studies/ARG-02/review.md`
- `repo/tools/runic/arg02.py`
- `repo/tests/runic/test_arg02.py`
- `repo/proofs/computational-certificate.json`
- `repo/proofs/computational-certificate.md`

**Acceptance**

- Independent replay accounts for every ARG-02 case and flags a deliberately altered record.
- The finite baseline and repository certificate still agree with the checkout.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg02.py tests/test_local_verification.py::test_rebuilt_proof_matches_committed_certificate && python3.12 docs/ash-runic-geometry/verify_baseline.py
```

## Risks and response

| Risk | Likelihood / impact | Prevention | If observed |
|---|---|---|---|
| An invariant is chosen to rescue a pair. | medium / high | Review geometry before opening outcomes. | Retire the affected map and reserve new evidence. |
| Agreement hides shared mistakes. | medium / medium | Use independent readers and stress fixtures. | Publish disagreements and repeat the quality audit. |
| Low coverage biases comparison. | low / high | Report exclusions by source family. | Stop confirmation if the frozen gate fails. |

## Verification and rollback

Start with a minimal valid case for each step, then inject a counterexample. In particular, test this failure mode — An invariant is chosen to rescue a pair. Check each acceptance criterion against the saved rows and independently recompute the final totals. Missing evidence is an explicit outcome. A missing required check is a failed verification.

Withdraw the ARG-02 release and identify downstream runs by its input and output digests. Keep the failed run and diagnosis outside the candidate release. Restore only the phase-owned changes from the last accepted revision, refresh the certificate and rerun the baseline. Retire the affected map and reserve new evidence. If a held-out answer was exposed, reserve new material for confirmation.

## Handoff

Release the reviewed evidence to [ARG-03](ARG-03.md), [ARG-07](ARG-07.md), [ARG-14](ARG-14.md). Keep failed checks open. Record an inconclusive result when the design cannot resolve the question.
