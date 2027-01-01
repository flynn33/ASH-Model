# ARG-05 · Bindrune and branching experiments

[All plans](README.md) · [Roadmap](../ROADMAP.md)

**Open research · plan validated**

Compare reproducible bindrune constructions and quantify what can be recovered after damage.

Segment union and binary addition treat shared features differently. Stored errors and changes to actual geometry require different controls.

**Requires** — [ARG-03](ARG-03.md)

**Inputs** — ARG-03 states and pair inventory, source segment IDs, affine anchors and frozen feature extraction.

## Design decision

Use one shared segment as a diagnostic. Union retains that segment and cancellation removes it. Remeasure the actual drawing after composing it. For a stored error, remove the known anchor, decode and restore the anchor only on success. Report identification separately when several source forms map to one state.

**Outside this phase** — Attributing modern designs to historical authors or treating geometric damage as a bit fault. Attributing historical intent without independent source evidence.

## Work and acceptance

The task order below follows the prerequisites in the ledger. Each numbered step owns one requirement. The commands are future checks. Write each named test with its stage and keep earlier checks passing. The paths start at the [phase workspace](README.md#execution-contract).

### 1. Define construction rules

Fix alignment, segment identity, orientation, intersection handling and drawability. For each admissible pair specify physical union, feature union and binary cancellation, including how parity is regenerated.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-05/construction.json`
- `repo/docs/ash-runic-geometry/studies/ARG-05/cases.json`
- `repo/tools/runic/arg05.py`
- `repo/tests/runic/test_arg05.py`

**Acceptance**

- A shared feature remains under union and disappears under cancellation.
- An odd payload sum regenerates bit 9 even when full-word union would be invalid.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg05.py::test_stage_1
```

### 2. Replay overlays

Apply each rule to the identical pair inventory and measure the drawn result again. Record collisions, nonrepresentable outcomes and deviations between the geometric and feature constructions.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-05/overlays.csv`
- `repo/docs/ash-runic-geometry/studies/ARG-05/drawings.json`
- `repo/tools/runic/arg05.py`
- `repo/tests/runic/test_arg05.py`

**Acceptance**

- Replaying an input pair reproduces its segments and state or rejection.
- Impossible drawings and disagreements remain in the denominator.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg05.py::test_stage_2
```

### 3. Trace branching histories

Record roots, parent paths, messages and transforms. Register the expansion and cycle policy before traversal. Recompute descendants from the parent log and distinguish path multiplicity from distinct states and drawings.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-05/paths.json`
- `repo/docs/ash-runic-geometry/studies/ARG-05/branches.csv`
- `repo/tools/runic/arg05.py`
- `repo/tests/runic/test_arg05.py`

**Acceptance**

- Two paths reaching one state retain separate histories.
- Applying one translation twice returns the parent state.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg05.py::test_stage_3
```

### 4. Challenge recovery

Test all single stored-coordinate flips at known affine anchors. Separately remove, add and displace individual segments, remeasure and compare against symmetric bit noise. Track recovery and unique identification separately.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-05/damage.csv`
- `repo/docs/ash-runic-geometry/studies/ARG-05/recovery.json`
- `repo/tools/runic/arg05.py`
- `repo/tests/runic/test_arg05.py`

**Acceptance**

- Each known-anchor single-bit case recovers the state under the strict decoder.
- Ambiguity, rejection, wrong recovery and correct recovery reconcile with trial totals.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg05.py::test_stage_4
```

### 5. Replay and release ARG-05

Recreate the phase outputs in a clean temporary directory. Compare all rows, rejection reasons and declared tolerances with the saved files. Record upstream commits, protocol, commands, input hashes, deviations and the supported conclusion. Write a release manifest and review note. Refresh the proof certificate from the checkout and independently compare the rebuilt certificate before handoff.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-05/release-manifest.json`
- `repo/docs/ash-runic-geometry/studies/ARG-05/review.md`
- `repo/tools/runic/arg05.py`
- `repo/tests/runic/test_arg05.py`
- `repo/proofs/computational-certificate.json`
- `repo/proofs/computational-certificate.md`

**Acceptance**

- Independent replay accounts for every ARG-05 case and flags a deliberately altered record.
- The finite baseline and repository certificate still agree with the checkout.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg05.py tests/test_local_verification.py::test_rebuilt_proof_matches_committed_certificate && python3.12 docs/ash-runic-geometry/verify_baseline.py
```

## Risks and response

| Risk | Likelihood / impact | Prevention | If observed |
|---|---|---|---|
| Overlay parity is copied incorrectly. | medium / high | Derive it after feature union. | Replay all affected constructions. |
| Duplicate paths inflate diversity. | medium / medium | Index states and drawings separately. | Recompute unique counts from the path log. |
| Decoding is confused with identification. | low / high | Track every inverse image of a state. | Withhold unique labels when several drawings agree. |

## Verification and rollback

Start with a minimal valid case for each step, then inject a counterexample. In particular, test this failure mode — Overlay parity is copied incorrectly. Check each acceptance criterion against the saved rows and independently recompute the final totals. Missing evidence is an explicit outcome. A missing required check is a failed verification.

Withdraw the ARG-05 release and identify downstream runs by its input and output digests. Keep the failed run and diagnosis outside the candidate release. Restore only the phase-owned changes from the last accepted revision, refresh the certificate and rerun the baseline. Replay all affected constructions. If a held-out answer was exposed, reserve new material for confirmation.

## Handoff

Release the reviewed evidence to [ARG-06](ARG-06.md). Keep failed checks open. Record an inconclusive result when the design cannot resolve the question.
