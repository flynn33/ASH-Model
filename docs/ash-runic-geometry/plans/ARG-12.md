# ARG-12 · Dimensional comparison

[All plans](README.md) · [Roadmap](../ROADMAP.md)

**Open research · plan validated**

Compare the generalization of a nine-dimensional projection with lower, higher and planar alternatives.

A larger edge dictionary may improve fit solely through extra choices. Comparisons need identical targets and explicit accounting of model and search complexity.

**Requires** — [ARG-07](ARG-07.md)

**Inputs** — ARG-07 training procedure, matrix, planar comparator, object splits and error definitions.

## Design decision

The d-cube has d × 2^(d−1) undirected edges. Keep the primary loss and failure cost identical across dimensions. Paired comparisons must include the same source objects. If selection already used ARG-07 test errors, treat reuse as exploratory until new held-out objects are available.

**Outside this phase** — Changing canonical ASH dimensions or selecting a favorable comparison after scoring. Attributing historical intent without independent source evidence.

## Work and acceptance

The task order below follows the prerequisites in the ledger. Each numbered step owns one requirement. The commands are future checks. Write each named test with its stage and keep earlier checks passing. The paths start at the [phase workspace](README.md#execution-contract).

### 1. Register fair competitors

Before viewing ARG-07 test scores, specify the planar dictionary, eight-, nine- and ten-dimensional models and any further comparisons. Freeze alignment, loss, complexity measures, search allowance and seed schedule.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-12/dimensions.json`
- `repo/docs/ash-runic-geometry/studies/ARG-12/budget.md`
- `repo/tools/runic/arg12.py`
- `repo/tests/runic/test_arg12.py`

**Acceptance**

- The design includes dimensions 8, 9 and 10 with the planar reference.
- If ARG-07 results influenced the design, a fresh common test set is required.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg12.py::test_stage_1
```

### 2. Audit capacity

Count vertices, edges, free parameters after constraints, alignment freedoms and admissible edge subsets. Track actual trials and convergence. Apply a common recorded policy to budget exhaustion.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-12/capacity.csv`
- `repo/docs/ash-runic-geometry/studies/ARG-12/trials.csv`
- `repo/tools/runic/arg12.py`
- `repo/tests/runic/test_arg12.py`

**Acceptance**

- Candidate edge counts are 1,024, 2,304 and 5,120 respectively before restrictions.
- An exhausted run remains a failed or censored fit under the registered rule.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg12.py::test_stage_2
```

### 3. Select on development objects

Train all models on identical source families. Choose settings only on development objects. Lock parameters and hyperparameters before using a shared test set and retain the original nine-dimensional fit for comparison.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-12/model-lock.json`
- `repo/docs/ash-runic-geometry/studies/ARG-12/tuning.csv`
- `repo/tools/runic/arg12.py`
- `repo/tests/runic/test_arg12.py`

**Acceptance**

- No family crosses development and held-out partitions.
- The nine-dimensional reference reproduces its registered development score.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg12.py::test_stage_3
```

### 4. Compare by object

Measure paired differences in endpoint and junction loss, coverage and cost. Report uncertainty clustered by independent object and adjusted contrasts. Repeat under the declared complexity penalties and tie policy.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-12/dimension-scores.csv`
- `repo/docs/ash-runic-geometry/studies/ARG-12/robustness.md`
- `repo/tools/runic/arg12.py`
- `repo/tests/runic/test_arg12.py`

**Acceptance**

- Each object has a result or failure reason for every model.
- A ranking reversal under complexity adjustment limits any superiority claim.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg12.py::test_stage_4
```

### 5. Replay and release ARG-12

Recreate the phase outputs in a clean temporary directory. Compare all rows, rejection reasons and declared tolerances with the saved files. Record upstream commits, protocol, commands, input hashes, deviations and the supported conclusion. Write a release manifest and review note. Refresh the proof certificate from the checkout and independently compare the rebuilt certificate before handoff.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-12/release-manifest.json`
- `repo/docs/ash-runic-geometry/studies/ARG-12/review.md`
- `repo/tools/runic/arg12.py`
- `repo/tests/runic/test_arg12.py`
- `repo/proofs/computational-certificate.json`
- `repo/proofs/computational-certificate.md`

**Acceptance**

- Independent replay accounts for every ARG-12 case and flags a deliberately altered record.
- The finite baseline and repository certificate still agree with the checkout.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg12.py tests/test_local_verification.py::test_rebuilt_proof_matches_committed_certificate && python3.12 docs/ash-runic-geometry/verify_baseline.py
```

## Risks and response

| Risk | Likelihood / impact | Prevention | If observed |
|---|---|---|---|
| Earlier test scores inform model choice. | medium / high | Register alternatives before scoring. | Use fresh comparable objects or mark the comparison exploratory. |
| Equal runtime hides unequal search. | medium / medium | Audit candidate counts and free parameters. | Report both effort-matched and unrestricted results separately. |
| Failed models drop difficult cases. | low / high | Keep a common object grid. | Repeat with predeclared failure penalties. |

## Verification and rollback

Start with a minimal valid case for each step, then inject a counterexample. In particular, test this failure mode — Earlier test scores inform model choice. Check each acceptance criterion against the saved rows and independently recompute the final totals. Missing evidence is an explicit outcome. A missing required check is a failed verification.

Withdraw the ARG-12 release and identify downstream runs by its input and output digests. Keep the failed run and diagnosis outside the candidate release. Restore only the phase-owned changes from the last accepted revision, refresh the certificate and rerun the baseline. Use fresh comparable objects or mark the comparison exploratory. If a held-out answer was exposed, reserve new material for confirmation.

## Handoff

Submit the dated evidence and limitations for the [ARG-06 supplement register](ARG-06.md).
