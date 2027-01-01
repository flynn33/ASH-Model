# ARG-06 · Research report and reproducibility package

[All plans](README.md) · [Roadmap](../ROADMAP.md)

**Open research · plan validated**

Release the original study with independent replay instructions and a precise record of what each result establishes.

The primary experiment and construction study can close independently of later investigations. Each later finding needs a dated supplement and its own evidence chain.

**Requires** — [ARG-04](ARG-04.md), [ARG-05](ARG-05.md)

**Inputs** — ARG-04 complete primary and control tables, ARG-05 replay logs, frozen inputs from ARG-01 through ARG-03.

## Design decision

Have a second reviewer start with the release manifest and no working cache. Reproduce the denominators, exclusions, null histogram, drawing histories and recovery counts. Ask the reviewer to identify which source supports each conclusion. Assign a correction revision if a claim cannot be reproduced.

**Outside this phase** — Waiting for all extensions or inferring historical intent from model fit. Attributing historical intent without independent source evidence.

## Work and acceptance

The task order below follows the prerequisites in the ledger. Each numbered step owns one requirement. The commands are future checks. Write each named test with its stage and keep earlier checks passing. The paths start at the [phase workspace](README.md#execution-contract).

### 1. Inventory the evidence

Bind each released input, protocol, source reference, transformation log and output to its revision, rights decision and content digest. Distinguish public files from evidence available only by catalogue reference.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-06/release-manifest.json`
- `repo/docs/ash-runic-geometry/studies/ARG-06/rights.csv`
- `repo/tools/runic/arg06.py`
- `repo/tests/runic/test_arg06.py`

**Acceptance**

- Changing any included artifact breaks the manifest check.
- Every omitted item has an access route or an explicit reproducibility limitation.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg06.py::test_stage_1
```

### 2. Trace conclusions

Map every table, figure and statement to a computation or source. Separate finite identities from observations, design decisions and interpretations. Identify deviations, shared evidence, limitations and unresolved tests.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-06/report.md`
- `repo/docs/ash-runic-geometry/studies/ARG-06/claims.csv`
- `repo/tools/runic/arg06.py`
- `repo/tests/runic/test_arg06.py`

**Acceptance**

- Each quantitative claim resolves to its input rows, method and denominator.
- Negative, ambiguous and uninformative outcomes survive editorial review.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg06.py::test_stage_2
```

### 3. Replay in isolation

Document environment, exact commands, declared numerical tolerances and ordering. Have an independent reviewer rebuild the tables from frozen inputs in a clean checkout and reconcile results against the manifest.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-06/replay.md`
- `repo/docs/ash-runic-geometry/studies/ARG-06/comparison.json`
- `repo/tools/runic/arg06.py`
- `repo/tests/runic/test_arg06.py`

**Acceptance**

- Exact tables agree after declared canonical sorting and every tolerance has a rationale.
- A modified count or missing evidence dependency triggers a failed comparison.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg06.py::test_stage_3
```

### 4. Prepare the release and supplement register

Record the reviewed revision and baseline report. Give each extension an entry for its protocol, software, outcomes, evidence overlap, replay and limitations. Keep absent results explicitly open.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-06/release.json`
- `repo/docs/ash-runic-geometry/studies/ARG-06/supplements.csv`
- `repo/tools/runic/arg06.py`
- `repo/tests/runic/test_arg06.py`

**Acceptance**

- The original release depends on both ARG-04 and ARG-05.
- All eight extensions have a status and no pending experiment contributes a conclusion.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg06.py::test_stage_4
```

### 5. Replay and release ARG-06

Recreate the phase outputs in a clean temporary directory. Compare all rows, rejection reasons and declared tolerances with the saved files. Record upstream commits, protocol, commands, input hashes, deviations and the supported conclusion. Write a release manifest and review note. Refresh the proof certificate from the checkout and independently compare the rebuilt certificate before handoff.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-06/release-manifest.json`
- `repo/docs/ash-runic-geometry/studies/ARG-06/review.md`
- `repo/tools/runic/arg06.py`
- `repo/tests/runic/test_arg06.py`
- `repo/proofs/computational-certificate.json`
- `repo/proofs/computational-certificate.md`

**Acceptance**

- Independent replay accounts for every ARG-06 case and flags a deliberately altered record.
- The finite baseline and repository certificate still agree with the checkout.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg06.py tests/test_local_verification.py::test_rebuilt_proof_matches_committed_certificate && python3.12 docs/ash-runic-geometry/verify_baseline.py
```

## Risks and response

| Risk | Likelihood / impact | Prevention | If observed |
|---|---|---|---|
| External readers cannot access an input. | medium / high | Inventory rights and locators early. | Limit replay claims to the accessible subset. |
| Manual edits alter a table. | medium / medium | Link every cell to a generation step. | Regenerate and re-review the report. |
| A later study reuses prior evidence. | low / high | Track source overlap by identifier. | Reclassify dependent comparisons and issue a dated correction. |

## Verification and rollback

Start with a minimal valid case for each step, then inject a counterexample. In particular, test this failure mode — External readers cannot access an input. Check each acceptance criterion against the saved rows and independently recompute the final totals. Missing evidence is an explicit outcome. A missing required check is a failed verification.

Withdraw the ARG-06 release and identify downstream runs by its input and output digests. Keep the failed run and diagnosis outside the candidate release. Restore only the phase-owned changes from the last accepted revision, refresh the certificate and rerun the baseline. Limit replay claims to the accessible subset. If a held-out answer was exposed, reserve new material for confirmation.

## Handoff

Keep failed checks open. Record an inconclusive result when the design cannot resolve the question.
