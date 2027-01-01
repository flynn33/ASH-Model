# ARG-00 · Finite reference and controls

[All plans](README.md) · [Roadmap](../ROADMAP.md)

**Completed baseline · replay audited**

Replay the finite baseline without changing the accepted reference data.

The original finite study is complete. Recheck it after changes to coordinate order, tables or dependencies and retain its historical status.

**Requires** — ASH 1.1.0

**Inputs** — baseline.json, verify_baseline.py, data/codewords.csv, data/ash-state-reference.csv.

## Design decision

Use the two controls together. The proposed Othala and Mannaz difference changes coordinate 8. The synthetic positive control changes a different support at the same distance. Neither fixture establishes a historical classification.

**Outside this phase** — Reassigning coordinates or fitting any rune. Attributing historical intent without independent source evidence.

## Work and acceptance

The task order below follows the prerequisites in the ledger. Each numbered step owns one requirement. The files listed here are read-only evidence.

### 1. Pin the code convention

Read the four rows against the canonical implementation. Reconstruct each message in left-to-right order and compare every resulting word to the published table.

**Evidence**

- `repo/docs/ash-runic-geometry/baseline.json`
- `repo/data/codewords.csv`

**Acceptance**

- Sixteen distinct words have weights 0, 4 and 8 with counts 1, 14 and 1.
- Coordinate 8 is fixed and coordinate 9 varies with parity.

```sh
cd repo && python3.12 -m pytest -q tests/test_code.py::test_exact_code_invariants tests/test_code.py::test_coordinate_9_is_active_parity_and_coordinate_8_is_code_invariant
```

### 2. Audit the state partition

Enumerate all binary words of length nine. Derive orbit minima and nearest distances from scratch and cross-check each reference row, including decoding ties.

**Evidence**

- `repo/data/ash-state-reference.csv`

**Acceptance**

- The partition contains 32 orbits, including 16 even orbits.
- The decoder counts are 16 exact, 144 corrected and 352 rejected.

```sh
cd repo && python3.12 -m pytest -q tests/test_code.py && python3.12 docs/ash-runic-geometry/verify_baseline.py
```

### 3. Rebuild incidence and relabelings

Intersect each parity-changing weight-four support with positions one through seven. Count pair incidence and generate all global changes of feature labels.

**Evidence**

- `repo/docs/ash-runic-geometry/verify_baseline.py`

**Acceptance**

- Seven lines cover 21 distinct pairs exactly once.
- The 5,040 permutations give 30 line sets of multiplicity 168.

```sh
cd repo && python3.12 docs/ash-runic-geometry/verify_baseline.py
```

### 4. Replay both controls

Check the provisional negative fixture by difference and orbit representative. Recompute the row-three positive fixture and retain its synthetic label in the record.

**Evidence**

- `repo/docs/ash-runic-geometry/baseline.json`
- `repo/docs/ash-runic-geometry/verify_baseline.py`

**Acceptance**

- The difference 101010010 is excluded from the code.
- The difference 101010100 is admitted without identifying a glyph.

```sh
cd repo && python3.12 docs/ash-runic-geometry/verify_baseline.py && python3.12 -m pytest -q tests/test_code.py::test_encode_and_exact_decode_are_bijections
```

## Risks and response

| Risk | Likelihood / impact | Prevention | If observed |
|---|---|---|---|
| Endianness reverses the invariant feature. | medium / high | Compare displayed coordinate 8 with index 7. | Stop at the first inconsistent message. |
| A test vector is mistaken for an observation. | medium / medium | Label both fixtures by purpose. | Withdraw the inferred identification. |
| Tables change with the generator. | low / high | Compare with the pinned reference commit. | Quarantine the divergent revision for independent review. |

## Verification and rollback

Rebuild all finite results by enumeration and compare against the pinned state table and both controls. Stop on any disagreement and retain the exact failing vector.

Stop on any mismatch. Keep the failing command, environment and row identifier. Return to the known reference checkout and compare the two baselines independently before resuming. Do not regenerate expectations to fit the failure.

## Handoff

Release the reviewed evidence to [ARG-01](ARG-01.md). Reopen only if the reference inputs change.
