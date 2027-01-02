# ARG-01 · Source atlas and transcription rules

[All plans](README.md) · [Roadmap](../ROADMAP.md)

**Active research · plan validated**

2027-01-01 · [Stage 1 catalogue](../studies/ARG-01/README.md) complete. The [stage 2 pilot](../studies/ARG-01/transcription.md) now has a [reversible development export](../studies/ARG-01/reconciliation.md) for 28 Kylver readings across 11 crops. The [Grumpan comparison](../studies/ARG-01/comparison.md) adds eight photographic readings and keeps the eight illustration readings separate. The [Lundberg follow-up](../studies/ARG-01/second-view.md) adds eight readings on a second photograph of the same object. The pilot still needs opposing connectivity decisions at the same contact.

The [corrected geometry study](../studies/ARG-01/scaling.md) scales the saved segments without additional image acquisition. Its 549 reversible checks cover 58 development records and three constructed controls. The [fixed-scale study](../studies/ARG-01/sensitivity.md) checks endpoint and graph choices across 52 readings. The [orientation study](../studies/ARG-01/invariance.md) covers all angles, mirrors and straight-line subdivision. The [endpoint study](../studies/ARG-01/bounds.md) bounds both scores across 52 readings and 82 comparisons. The [Kylver position study](../studies/ARG-01/positions.md) groups 15 recorded, gap-free readings into eight positions. Twenty-five position pairs are separated and three can match exactly. The [length result](../studies/ARG-01/length.md) resolves all three collisions. The [source review](../studies/ARG-01/source-review.md) records the exclusion of all 24 identities from primary analysis pending the [disputed junction](../studies/ARG-01/junction-review.md) and pilot review. These development studies leave the pilot acceptance criteria unchanged.

Build a source atlas that preserves enough evidence to repeat every transcription independently.

No approved glyph atlas exists. Every later study depends on distinguishing historical geometry, [corrected geometry](../studies/ARG-01/correction.md) and the later ASH encoding.

**Requires** — [ARG-00](ARG-00.md)

**Inputs** — ARG-00 replay, dated object records, scholarly editions, rights statements.

## Design decision

Begin with one intact mark, one damaged mark and one disputed junction. Compare independent endpoint records before scaling up. Construct a straight segment between the supported endpoints of each continuous run. Retain the input record and justify any separate change to endpoints or connectivity. Each segment needs a source ID, form ID, segment ID, endpoints, units, visibility, links to junctions and a reversible edit history. Record source-family membership before choosing primary forms.

**Outside this phase** — Fitting features to orbit membership or selecting preferred meanings. Attributing historical intent without independent source evidence.

## Work and acceptance

The task order below follows the prerequisites in the ledger. Each numbered step owns one requirement. Stage 1 and the stage 2 export checks are implemented. The export test checks preservation of evidence. The case requirements below still govern progression. Write each named test with its stage and keep earlier checks passing. The paths start at the [phase workspace](README.md#execution-contract).

### 1. Catalogue the witnesses

Inventory the 24 identities. Give every object, impression, edition and variant stable identifiers. Record accession or edition locator, region, date interval, attribution, uncertainty and reuse terms.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-01/sources.csv`
- `repo/docs/ash-runic-geometry/studies/ARG-01/identities.csv`
- `repo/tools/runic/arg01.py`
- `repo/tests/runic/test_arg01.py`

**Acceptance**

- All 24 identities have evidence or an explicit gap.
- A record missing a locator or reusing an object ID for a different object fails review.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg01.py::test_stage_1
```

### 2. Transcribe geometry twice

Write the decision guide before comparing readings. Two readers mark observed endpoints, orientation, scale, gaps, junctions and crossings independently. Save reversible transforms and raw coordinates.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-01/transcription.md`
- `repo/docs/ash-runic-geometry/studies/ARG-01/readings.json`
- `repo/docs/ash-runic-geometry/studies/ARG-01/atlas.json`
- `repo/tools/runic/arg01.py`
- `repo/tests/runic/test_arg01.py`

**Acceptance**

- An inverse transform reconstructs the recorded points within declared measurement precision.
- Unknown segments survive export as unknown and disputed junctions retain both readings.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg01.py::test_stage_2
```

### 3. Separate contextual evidence

Record the visible order, boundaries and reading direction by object. Link alternatives and later reconstructions explicitly. Store meanings in a separate table with wording, language, dating, translation and source type.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-01/sequences.csv`
- `repo/docs/ash-runic-geometry/studies/ARG-01/relations.csv`
- `repo/tools/runic/arg01.py`
- `repo/tests/runic/test_arg01.py`

**Acceptance**

- Inferred dividers cannot enter the observed-only view.
- The geometry export excludes glosses and relation labels.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg01.py::test_stage_3
```

### 4. Partition source families

Group copies, shared dies and derivative editions before allocating objects. Rank primary forms by declared source quality. Reserve development, replication and prediction examples and document angular controls and disagreements.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-01/splits.csv`
- `repo/docs/ash-runic-geometry/studies/ARG-01/control-pool.csv`
- `repo/docs/ash-runic-geometry/studies/ARG-01/review.csv`
- `repo/tools/runic/arg01.py`
- `repo/tests/runic/test_arg01.py`

**Acceptance**

- No source family crosses an independent split and a duplicate-injection test fails.
- Every identity has a primary selection reason or exclusion and shortages remain visible.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg01.py::test_stage_4
```

### 5. Replay and release ARG-01

Recreate the phase outputs in a clean temporary directory. Compare all rows, rejection reasons and declared tolerances with the saved files. Record upstream commits, protocol, commands, input hashes, deviations and the supported conclusion. Write a release manifest and review note. Refresh the proof certificate from the checkout and independently compare the rebuilt certificate before handoff.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-01/release-manifest.json`
- `repo/docs/ash-runic-geometry/studies/ARG-01/review.md`
- `repo/tools/runic/arg01.py`
- `repo/tests/runic/test_arg01.py`
- `repo/proofs/computational-certificate.json`
- `repo/proofs/computational-certificate.md`

**Acceptance**

- Independent replay accounts for every ARG-01 case and flags a deliberately altered record.
- The finite baseline and repository certificate still agree with the checkout.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg01.py tests/test_local_verification.py::test_rebuilt_proof_matches_committed_certificate && python3.12 docs/ash-runic-geometry/verify_baseline.py
```

## Risks and response

| Risk | Likelihood / impact | Prevention | If observed |
|---|---|---|---|
| Multiple impressions inflate sample size. | medium / high | Cluster by object and shared die. | Merge dependent records and redo all affected splits. |
| Readers disagree about damage. | medium / medium | Retain two blind transcriptions. | Use alternate graphs for sensitivity or exclude with a reason. |
| A restricted image enters the package. | low / high | Store a rights decision with every source. | Replace unlicensed copies with catalogue locators and recheck the release. |

## Verification and rollback

Start with a minimal valid case for each step, then inject a counterexample. In particular, test this failure mode — Multiple impressions inflate sample size. Check each acceptance criterion against the saved rows and independently recompute the final totals. Missing evidence is an explicit outcome. A missing required check is a failed verification.

Withdraw the ARG-01 release and identify downstream runs by its input and output digests. Keep the failed run and diagnosis outside the candidate release. Restore only the phase-owned changes from the last accepted revision, refresh the certificate and rerun the baseline. Merge dependent records and redo all affected splits. If a held-out answer was exposed, reserve new material for confirmation.

## Handoff

Release the reviewed evidence to [ARG-02](ARG-02.md), [ARG-07](ARG-07.md). Keep failed checks open. Record an inconclusive result when the design cannot resolve the question.
