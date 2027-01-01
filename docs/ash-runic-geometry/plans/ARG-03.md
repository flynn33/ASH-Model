# ARG-03 · State catalogue and pair audit

[All plans](README.md) · [Roadmap](../ROADMAP.md)

**Open research · plan validated**

Publish a complete state catalogue and independently check every unordered identity pair.

A frozen map allows a reproducible distinction between duplicated encodings, translations and unrelated states. A distance alone cannot classify a pair.

**Requires** — [ARG-02](ARG-02.md)

**Inputs** — ARG-02 registration.json, encoding-v1.json, approved ARG-01 graphs and ASH reference tables.

## Design decision

Keep identity, form and observation IDs distinct. Sort the pair key by identity. Record both input states, changed coordinates, translation message, orbit equality and exclusion code. Reconcile the 276 rows into missing, collision, eligible and other distinct pairs without double counting.

**Outside this phase** — Changing a frozen feature or inferring meaning from proximity. Attributing historical intent without independent source evidence.

## Work and acceptance

The task order below follows the prerequisites in the ledger. Each numbered step owns one requirement. The commands are future checks. Write each named test with its stage and keep earlier checks passing. The paths start at the [phase workspace](README.md#execution-contract).

### 1. Bind the inputs

Check hashes, authorization for measurement and the keyed list of 24 primary identity slots. Attach missing and excluded statuses before joining any features or outcomes.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-03/inventory.csv`
- `repo/tools/runic/arg03.py`
- `repo/tests/runic/test_arg03.py`

**Acceptance**

- Duplicate primary assignments fail the join.
- Missing identities retain stable slots and reasons.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg03.py::test_stage_1
```

### 2. Compute state descriptors

Store the eight features, integrity bit, encoding version, minimum representative, syndrome, minimum distance and strict decode status. Preserve leading zeros as text and retain failures separately.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-03/states.csv`
- `repo/tools/runic/arg03.py`
- `repo/tests/runic/test_arg03.py`

**Acceptance**

- All accepted states match the reference row keyed by nine displayed digits.
- A parity error or silently coerced missing bit fails validation.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg03.py::test_stage_2
```

### 3. Enumerate the pair space

Order identity keys and emit each unordered pair exactly once. For every measured pair record binary difference, one-based support, eligibility, collision and the unique translation message when present.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-03/pairs.csv`
- `repo/tools/runic/arg03.py`
- `repo/tests/runic/test_arg03.py`

**Acceptance**

- Exactly 276 distinct rows include excluded pairs with reasons.
- Identity differences of zero cannot count as nontrivial translations.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg03.py::test_stage_3
```

### 4. Cross-check independent routes

Compare direct difference membership with representative equality and syndrome equality. Replay both baseline fixtures, label every disputed shape and distinguish original from shifted or mirrored forms.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-03/crosscheck.json`
- `repo/docs/ash-runic-geometry/studies/ARG-03/exceptions.csv`
- `repo/tools/runic/arg03.py`
- `repo/tests/runic/test_arg03.py`

**Acceptance**

- Every measured pair agrees by all three routes or blocks the release.
- No Dagaz or Ingwaz comparison is scored from an undocumented redraw.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg03.py::test_stage_4
```

### 5. Replay and release ARG-03

Recreate the phase outputs in a clean temporary directory. Compare all rows, rejection reasons and declared tolerances with the saved files. Record upstream commits, protocol, commands, input hashes, deviations and the supported conclusion. Write a release manifest and review note. Refresh the proof certificate from the checkout and independently compare the rebuilt certificate before handoff.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-03/release-manifest.json`
- `repo/docs/ash-runic-geometry/studies/ARG-03/review.md`
- `repo/tools/runic/arg03.py`
- `repo/tests/runic/test_arg03.py`
- `repo/proofs/computational-certificate.json`
- `repo/proofs/computational-certificate.md`

**Acceptance**

- Independent replay accounts for every ARG-03 case and flags a deliberately altered record.
- The finite baseline and repository certificate still agree with the checkout.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg03.py tests/test_local_verification.py::test_rebuilt_proof_matches_committed_certificate && python3.12 docs/ash-runic-geometry/verify_baseline.py
```

## Risks and response

| Risk | Likelihood / impact | Prevention | If observed |
|---|---|---|---|
| CSV readers drop leading zeros. | medium / high | Declare fixed-width string fields. | Reject and regenerate malformed rows. |
| Missing records disappear in joins. | medium / medium | Generate the identity grid first. | Restore missing slots and repeat all counts. |
| A shared library bug affects both routes. | low / high | Enumerate translations independently of syndrome evaluation. | Isolate the first counterexample and suspend downstream use. |

## Verification and rollback

Start with a minimal valid case for each step, then inject a counterexample. In particular, test this failure mode — CSV readers drop leading zeros. Check each acceptance criterion against the saved rows and independently recompute the final totals. Missing evidence is an explicit outcome. A missing required check is a failed verification.

Withdraw the ARG-03 release and identify downstream runs by its input and output digests. Keep the failed run and diagnosis outside the candidate release. Restore only the phase-owned changes from the last accepted revision, refresh the certificate and rerun the baseline. Reject and regenerate malformed rows. If a held-out answer was exposed, reserve new material for confirmation.

## Handoff

Release the reviewed evidence to [ARG-04](ARG-04.md), [ARG-05](ARG-05.md), [ARG-08](ARG-08.md), [ARG-09](ARG-09.md), [ARG-10](ARG-10.md), [ARG-11](ARG-11.md), [ARG-13](ARG-13.md). Keep failed checks open. Record an inconclusive result when the design cannot resolve the question.
