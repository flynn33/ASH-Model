# ARG-04 · Exact comparison and replication

[All plans](README.md) · [Roadmap](../ROADMAP.md)

**Open research · plan validated**

Measure whether the frozen encoding yields excess orbit matches and test whether the effect replicates.

Only distinct states with equal eighth coordinates and three or four changed mutable features distinguish labelings in the primary statistic.

**Requires** — [ARG-03](ARG-03.md)

**Inputs** — ARG-03 pairs.csv and states.csv, ARG-02 protocol, locked controls and replication split.

## Design decision

For eligible pairs let S count hits. The exact upper tail is the number of global permutations with a hit count at least S divided by 5,040. Count ties once per permutation. Include each identity pair at its declared weight. Only 30 distinct designs contribute, so a smaller claimed tail than 1/30 requires investigation.

**Outside this phase** — Redefining the primary statistic after inspection or treating permutations as independent data. Attributing historical intent without independent source evidence.

## Work and acceptance

The task order below follows the prerequisites in the ledger. Each numbered step owns one requirement. The commands are future checks. Write each named test with its stage and keep earlier checks passing. The paths start at the [phase workspace](README.md#execution-contract).

### 1. Recover the denominator

Recreate eligibility from the raw states, keeping repeated state pairs at their declared identity multiplicity. Count observed same-orbit pairs S and eligible pairs N and record exclusions by cause.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-04/eligible.csv`
- `repo/docs/ash-runic-geometry/studies/ARG-04/counts.json`
- `repo/tools/runic/arg04.py`
- `repo/tests/runic/test_arg04.py`

**Acceptance**

- A zero N produces an uninformative outcome without a rate.
- Distances with one, two, five, six or seven mutable changes cannot contribute.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg04.py::test_stage_1
```

### 2. Enumerate the exact null

Apply each of the 5,040 global permutations to every row together with positions 8 and 9 held fixed. Count hits by design and compare the full histogram with a separate 30-design enumeration.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-04/permutations.csv`
- `repo/docs/ash-runic-geometry/studies/ARG-04/histogram.json`
- `repo/tools/runic/arg04.py`
- `repo/tests/runic/test_arg04.py`

**Acceptance**

- Each line set occurs 168 times and the null mean equals N divided by five.
- A one-pair fixture has a hit fraction of one fifth.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg04.py::test_stage_2
```

### 3. Estimate the contrast

Report S minus N divided by five, the rate difference when defined and the fraction of all counts at least S. Preserve ties and distinguish the conditional permutation tail from sampling uncertainty.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-04/effect.json`
- `repo/docs/ash-runic-geometry/studies/ARG-04/uncertainty.md`
- `repo/tools/runic/arg04.py`
- `repo/tests/runic/test_arg04.py`

**Acceptance**

- The upper tail includes the identity and all ties, with minimum positive resolution 1/30.
- Uncertainty uses the registered source-family method or records why it is inestimable.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg04.py::test_stage_3
```

### 4. Replicate without retuning

Run the same frozen scoring on symbols matched for stroke count, orientation and junction count, then on reserved variants. Report imbalance, ambiguity exclusions and whether each comparison sustains the original interpretation.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-04/matched.csv`
- `repo/docs/ash-runic-geometry/studies/ARG-04/replication.csv`
- `repo/docs/ash-runic-geometry/studies/ARG-04/sensitivity.md`
- `repo/tools/runic/arg04.py`
- `repo/tests/runic/test_arg04.py`

**Acceptance**

- Unmatched cases and all reduced denominators appear in the report.
- Comparable control excess limits specificity and unstable replication remains explicit.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg04.py::test_stage_4
```

### 5. Replay and release ARG-04

Recreate the phase outputs in a clean temporary directory. Compare all rows, rejection reasons and declared tolerances with the saved files. Record upstream commits, protocol, commands, input hashes, deviations and the supported conclusion. Write a release manifest and review note. Refresh the proof certificate from the checkout and independently compare the rebuilt certificate before handoff.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-04/release-manifest.json`
- `repo/docs/ash-runic-geometry/studies/ARG-04/review.md`
- `repo/tools/runic/arg04.py`
- `repo/tests/runic/test_arg04.py`
- `repo/proofs/computational-certificate.json`
- `repo/proofs/computational-certificate.md`

**Acceptance**

- Independent replay accounts for every ARG-04 case and flags a deliberately altered record.
- The finite baseline and repository certificate still agree with the checkout.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg04.py tests/test_local_verification.py::test_rebuilt_proof_matches_committed_certificate && python3.12 docs/ash-runic-geometry/verify_baseline.py
```

## Risks and response

| Risk | Likelihood / impact | Prevention | If observed |
|---|---|---|---|
| Pairwise shuffling breaks dependence. | medium / high | Use one permutation per dataset. | Discard the invalid null distribution and enumerate again. |
| Weak matches favor the runes. | medium / medium | Publish balance diagnostics. | Restrict interpretation to matched strata. |
| Replication data guided tuning. | low / high | Check source-family hashes and access history. | Treat contaminated results as exploratory. |

## Verification and rollback

Start with a minimal valid case for each step, then inject a counterexample. In particular, test this failure mode — Pairwise shuffling breaks dependence. Check each acceptance criterion against the saved rows and independently recompute the final totals. Missing evidence is an explicit outcome. A missing required check is a failed verification.

Withdraw the ARG-04 release and identify downstream runs by its input and output digests. Keep the failed run and diagnosis outside the candidate release. Restore only the phase-owned changes from the last accepted revision, refresh the certificate and rerun the baseline. Discard the invalid null distribution and enumerate again. If a held-out answer was exposed, reserve new material for confirmation.

## Handoff

Release the reviewed evidence to [ARG-06](ARG-06.md). Keep failed checks open. Record an inconclusive result when the design cannot resolve the question.
