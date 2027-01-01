# ARG-11 · Semantic algebra

[All plans](README.md) · [Roadmap](../ROADMAP.md)

**Open research · plan validated**

Test whether independently sourced semantic relations recur under the same nonzero ASH translations.

Later glosses, reconstructed names and observed wording offer different evidence. The category scheme must be fixed without seeing translation outcomes.

**Requires** — [ARG-03](ARG-03.md), [ARG-10](ARG-10.md)

**Inputs** — ARG-01 source table, ARG-03 states and ARG-10 operator register, joined only after blind annotation.

## Design decision

Build the denominator from pairs of relation examples sharing neither an identity nor dependent provenance. Report unmatched and inadmissible examples rather than conditioning on successful translations. Freeze the annotation file before joining ARG-10 outputs, even if the computations run later.

**Outside this phase** — Inferring ancient intent from a statistical association or testing motivating examples as fresh evidence. Attributing historical intent without independent source evidence.

## Work and acceptance

The task order below follows the prerequisites in the ledger. Each numbered step owns one requirement. The commands are future checks. Write each named test with its stage and keep earlier checks passing. The paths start at the [phase workspace](README.md#execution-contract).

### 1. Define the reading protocol

Before opening operator results, separate sources by language, date, tradition and evidence type. Draft category definitions, exclusion rules and examples. Identify prior exploratory pairs and mark disputed attributions.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-11/codebook.md`
- `repo/docs/ash-runic-geometry/studies/ARG-11/evidence.csv`
- `repo/tools/runic/arg11.py`
- `repo/tests/runic/test_arg11.py`

**Acceptance**

- Every gloss resolves to a source locator and evidence class.
- Prior examples and modern interpretations remain outside historical confirmation.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg11.py::test_stage_1
```

### 2. Obtain independent labels

Use independent readers blinded to the encodings. Save original labels, disagreements, abstentions and adjudication. Report raw agreement and an appropriate chance-corrected measure with undefined cases explained.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-11/labels.csv`
- `repo/docs/ash-runic-geometry/studies/ARG-11/agreement.json`
- `repo/tools/runic/arg11.py`
- `repo/tests/runic/test_arg11.py`

**Acceptance**

- Original annotations survive adjudication and carry independent reader IDs.
- A dated label digest precedes access to the state and operator tables.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg11.py::test_stage_2
```

### 3. Count repeated translations

Join the frozen labels to operator IDs. Within each category count comparisons of independent, disjoint pairs that share the same admissible nonzero difference. Record denominators and rejected cases by source group.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-11/recurrence.csv`
- `repo/docs/ash-runic-geometry/studies/ARG-11/exclusions.csv`
- `repo/tools/runic/arg11.py`
- `repo/tests/runic/test_arg11.py`

**Acceptance**

- Pairs sharing an identity cannot serve as independent confirmations.
- Empty categories and groups with only one pair have no estimated recurrence rate.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg11.py::test_stage_3
```

### 4. Evaluate the association

Permute whole identity labels within exchangeable source groups. Rebuild incident relations jointly and report recurrence excess, uncertainty, multiplicity adjustment and reserved replication by tradition.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-11/semantic-null.json`
- `repo/docs/ash-runic-geometry/studies/ARG-11/stratified.csv`
- `repo/tools/runic/arg11.py`
- `repo/tests/runic/test_arg11.py`

**Acceptance**

- A repeated identity retains one label throughout each shuffle.
- Sparse strata and disagreement sensitivity appear alongside pooled results.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg11.py::test_stage_4
```

### 5. Replay and release ARG-11

Recreate the phase outputs in a clean temporary directory. Compare all rows, rejection reasons and declared tolerances with the saved files. Record upstream commits, protocol, commands, input hashes, deviations and the supported conclusion. Write a release manifest and review note. Refresh the proof certificate from the checkout and independently compare the rebuilt certificate before handoff.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-11/release-manifest.json`
- `repo/docs/ash-runic-geometry/studies/ARG-11/review.md`
- `repo/tools/runic/arg11.py`
- `repo/tests/runic/test_arg11.py`
- `repo/proofs/computational-certificate.json`
- `repo/proofs/computational-certificate.md`

**Acceptance**

- Independent replay accounts for every ARG-11 case and flags a deliberately altered record.
- The finite baseline and repository certificate still agree with the checkout.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg11.py tests/test_local_verification.py::test_rebuilt_proof_matches_committed_certificate && python3.12 docs/ash-runic-geometry/verify_baseline.py
```

## Risks and response

| Risk | Likelihood / impact | Prevention | If observed |
|---|---|---|---|
| Readers infer categories from state outputs. | medium / high | Separate annotation and geometric records. | Repeat labeling on untouched material with different readers. |
| Later evidence is projected backwards. | medium / medium | Record chronology and witness type. | Withdraw the historical inference and report the later tradition separately. |
| Many rare categories admit chance matches. | low / high | Freeze categories and the test family. | Mark underpowered categories unresolved. |

## Verification and rollback

Start with a minimal valid case for each step, then inject a counterexample. In particular, test this failure mode — Readers infer categories from state outputs. Check each acceptance criterion against the saved rows and independently recompute the final totals. Missing evidence is an explicit outcome. A missing required check is a failed verification.

Withdraw the ARG-11 release and identify downstream runs by its input and output digests. Keep the failed run and diagnosis outside the candidate release. Restore only the phase-owned changes from the last accepted revision, refresh the certificate and rerun the baseline. Repeat labeling on untouched material with different readers. If a held-out answer was exposed, reserve new material for confirmation.

## Handoff

Submit the dated evidence and limitations for the [ARG-06 supplement register](ARG-06.md).
