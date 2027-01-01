# ARG-07 · Higher-dimensional projections

[All plans](README.md) · [Roadmap](../ROADMAP.md)

**Open research · plan validated**

Test whether one linear projection of a nine-cube accounts for held-out rune geometry better than a planar dictionary.

The binary state map does not determine a real projection. This study needs normalized stroke graphs, a fixed correspondence rule and a fair accounting of edge search.

**Requires** — [ARG-01](ARG-01.md), [ARG-02](ARG-02.md)

**Inputs** — ARG-01 endpoint graphs, ARG-02 registered splits and matching protocols.

## Design decision

For each observed endpoint use a declared scale and a single shared 2 × 9 matrix. A projected edge is a signed column before alignment. Count how many candidate subsets the search inspects. A test image used for subset matching supports a reconstruction score, not a blind prediction. Reserve separate targets for ARG-14.

**Outside this phase** — Fitting one projection per glyph or interpreting geometric fits as physical dimensions. Attributing historical intent without independent source evidence.

## Work and acceptance

The task order below follows the prerequisites in the ledger. Each numbered step owns one requirement. The commands are future checks. Write each named test with its stage and keep earlier checks passing. The paths start at the [phase workspace](README.md#execution-contract).

### 1. Specify the projection family

Place vertices in the real unit nine-cube. Define edges by one differing coordinate. Register permissible subsets, overlap handling, alignment, unmatched penalties, cost budget and comparable planar dictionary before scoring.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-07/projection-protocol.md`
- `repo/docs/ash-runic-geometry/studies/ARG-07/candidates.json`
- `repo/tools/runic/arg07.py`
- `repo/tests/runic/test_arg07.py`

**Acceptance**

- Enumeration has 512 vertices and 2,304 undirected edges.
- Coincident endpoints and collapsed edges follow declared rules.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg07.py::test_stage_1
```

### 2. Fit the shared map

Use training objects only to estimate one two-by-nine matrix. Fit the planar dictionary on the same sources. Record initialization, search history, free parameters, alignment degrees and tie handling.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-07/matrix.json`
- `repo/docs/ash-runic-geometry/studies/ARG-07/dictionary.json`
- `repo/docs/ash-runic-geometry/studies/ARG-07/fit-log.csv`
- `repo/tools/runic/arg07.py`
- `repo/tests/runic/test_arg07.py`

**Acceptance**

- All training IDs belong to the allowed split and each fit has an immutable digest.
- A per-target matrix or test-driven tuning invalidates the fit.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg07.py::test_stage_2
```

### 3. Reconstruct unseen drawings

With parameters fixed, apply the declared subset search and common alignments. Save vertex pairs, selected edges, transformed segments, residuals, unmatched strokes, cost and failure cause for every target.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-07/edges.csv`
- `repo/docs/ash-runic-geometry/studies/ARG-07/reconstructions.json`
- `repo/tools/runic/arg07.py`
- `repo/tests/runic/test_arg07.py`

**Acceptance**

- Each successful drawing reconstructs from its edge list, matrix and allowed alignment.
- Unmatched, degenerate and over-budget results remain observable.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg07.py::test_stage_3
```

### 4. Compare paired errors

Compare endpoint displacement normalized by source scale, junction errors, coverage and search cost on matched targets. Report paired uncertainty by object family and sensitivity to failed fits and control symbols.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-07/projection-errors.csv`
- `repo/docs/ash-runic-geometry/studies/ARG-07/comparison.json`
- `repo/tools/runic/arg07.py`
- `repo/tests/runic/test_arg07.py`

**Acceptance**

- Identical synthetic drawings have zero residual after a permitted alignment.
- Every claimed gain has a paired denominator and a complexity comparison.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg07.py::test_stage_4
```

### 5. Replay and release ARG-07

Recreate the phase outputs in a clean temporary directory. Compare all rows, rejection reasons and declared tolerances with the saved files. Record upstream commits, protocol, commands, input hashes, deviations and the supported conclusion. Write a release manifest and review note. Refresh the proof certificate from the checkout and independently compare the rebuilt certificate before handoff.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-07/release-manifest.json`
- `repo/docs/ash-runic-geometry/studies/ARG-07/review.md`
- `repo/tools/runic/arg07.py`
- `repo/tests/runic/test_arg07.py`
- `repo/proofs/computational-certificate.json`
- `repo/proofs/computational-certificate.md`

**Acceptance**

- Independent replay accounts for every ARG-07 case and flags a deliberately altered record.
- The finite baseline and repository certificate still agree with the checkout.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg07.py tests/test_local_verification.py::test_rebuilt_proof_matches_committed_certificate && python3.12 docs/ash-runic-geometry/verify_baseline.py
```

## Risks and response

| Risk | Likelihood / impact | Prevention | If observed |
|---|---|---|---|
| An edge search memorizes the target. | medium / high | Record candidates examined and admissible alignments. | Restrict inference to matched search effort. |
| Unmatched strokes disappear from loss. | medium / medium | Prespecify penalties and count failures. | Recompute scores including uncovered marks. |
| A comparator sees fewer opportunities. | low / high | Share training splits and fitting rules. | Declare an unfair comparison inconclusive. |

## Verification and rollback

Start with a minimal valid case for each step, then inject a counterexample. In particular, test this failure mode — An edge search memorizes the target. Check each acceptance criterion against the saved rows and independently recompute the final totals. Missing evidence is an explicit outcome. A missing required check is a failed verification.

Withdraw the ARG-07 release and identify downstream runs by its input and output digests. Keep the failed run and diagnosis outside the candidate release. Restore only the phase-owned changes from the last accepted revision, refresh the certificate and rerun the baseline. Restrict inference to matched search effort. If a held-out answer was exposed, reserve new material for confirmation.

## Handoff

Release the reviewed evidence to [ARG-12](ARG-12.md). Submit the dated evidence and limitations for the [ARG-06 supplement register](ARG-06.md).
