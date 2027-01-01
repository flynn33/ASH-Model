# ARG-08 · Ætt algebra

[All plans](README.md) · [Roadmap](../ROADMAP.md)

**Open research · plan validated**

Test exact and partial agreement between sourced groups of eight and translates of the ASH subcode K.

An eight-member algebraic set exists independently of the historical grouping. Agreement must survive a fixed encoding and plausible alternative readings.

**Requires** — [ARG-03](ARG-03.md)

**Inputs** — ARG-03 accepted states and ARG-01 source-specific sequences, boundaries and alternatives.

## Design decision

Use the first three generator rows to build an independent set of eight codewords. After selecting any group member as anchor, translate the set and compare exactly. Equality of coordinates 8 and 9 alone is insufficient. Report all proposed groups even if one fails immediately.

**Outside this phase** — Choosing an order to improve the match or inferring correspondence from cardinality alone. Attributing historical intent without independent source evidence.

## Work and acceptance

The task order below follows the prerequisites in the ledger. Each numbered step owns one requirement. The commands are future checks. Write each named test with its stage and keep earlier checks passing. The paths start at the [phase workspace](README.md#execution-contract).

### 1. Fix the group hypotheses

Record the three groups and their eight positions per source reading before joining states. Preserve editorial reconstructions and unknown slots. Define group-size and missingness constraints for randomization.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-08/groups.csv`
- `repo/docs/ash-runic-geometry/studies/ARG-08/group-protocol.md`
- `repo/tools/runic/arg08.py`
- `repo/tests/runic/test_arg08.py`

**Acceptance**

- No identity occupies two positions in one proposed complete partition.
- A gap stays unresolved rather than being filled to force agreement.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg08.py::test_stage_1
```

### 2. Enumerate the subcode

Build K by filtering the 16 words for zero coordinate 9. Cross-check against the span of rows one through three. Generate a translate from each available anchor and compare sets independent of order.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-08/subcode.json`
- `repo/docs/ash-runic-geometry/studies/ARG-08/translates.csv`
- `repo/tools/runic/arg08.py`
- `repo/tests/runic/test_arg08.py`

**Acceptance**

- K has eight members and seven nonzero weight-four elements.
- Changing the anchor inside one translate leaves its member set unchanged.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg08.py::test_stage_2
```

### 3. Search for counterexamples

Test each source group for eight distinct measured states, common coordinates 8 and 9, and exact equality with its translate. Check distinctness across groups. List missing members, collisions and incompatible pairs.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-08/membership.csv`
- `repo/docs/ash-runic-geometry/studies/ARG-08/witnesses.json`
- `repo/tools/runic/arg08.py`
- `repo/tests/runic/test_arg08.py`

**Acceptance**

- An incompatible observed pair refutes that exact assignment even with gaps.
- An incomplete compatible group is unresolved and a repeated state defeats a bijection.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg08.py::test_stage_3
```

### 4. Measure partial support

Count within-group identity pairs with nonzero difference in K. Shuffle identity assignments jointly under the registered sizes and missingness rule. Record exact enumeration or seeded sampling uncertainty and alternate readings.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-08/group-null.csv`
- `repo/docs/ash-runic-geometry/studies/ARG-08/alternatives.md`
- `repo/tools/runic/arg08.py`
- `repo/tests/runic/test_arg08.py`

**Acceptance**

- Complete groups contribute 84 possible within-group pairs in total.
- A null dataset and an exact synthetic partition yield their independently calculated counts.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg08.py::test_stage_4
```

### 5. Replay and release ARG-08

Recreate the phase outputs in a clean temporary directory. Compare all rows, rejection reasons and declared tolerances with the saved files. Record upstream commits, protocol, commands, input hashes, deviations and the supported conclusion. Write a release manifest and review note. Refresh the proof certificate from the checkout and independently compare the rebuilt certificate before handoff.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-08/release-manifest.json`
- `repo/docs/ash-runic-geometry/studies/ARG-08/review.md`
- `repo/tools/runic/arg08.py`
- `repo/tests/runic/test_arg08.py`
- `repo/proofs/computational-certificate.json`
- `repo/proofs/computational-certificate.md`

**Acceptance**

- Independent replay accounts for every ARG-08 case and flags a deliberately altered record.
- The finite baseline and repository certificate still agree with the checkout.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg08.py tests/test_local_verification.py::test_rebuilt_proof_matches_committed_certificate && python3.12 docs/ash-runic-geometry/verify_baseline.py
```

## Risks and response

| Risk | Likelihood / impact | Prevention | If observed |
|---|---|---|---|
| A modern ordering overrides a witness. | medium / high | Keep a partition per reading. | Report incompatible readings separately. |
| A duplicated state mimics a full group. | medium / medium | Count distinct states and collisions. | Reject the exact assignment and retain the partial score. |
| Many partitions are tried selectively. | low / high | Register the family of readings. | Report adjusted comparisons and every attempted grouping. |

## Verification and rollback

Start with a minimal valid case for each step, then inject a counterexample. In particular, test this failure mode — A modern ordering overrides a witness. Check each acceptance criterion against the saved rows and independently recompute the final totals. Missing evidence is an explicit outcome. A missing required check is a failed verification.

Withdraw the ARG-08 release and identify downstream runs by its input and output digests. Keep the failed run and diagnosis outside the candidate release. Restore only the phase-owned changes from the last accepted revision, refresh the certificate and rerun the baseline. Report incompatible readings separately. If a held-out answer was exposed, reserve new material for confirmation.

## Handoff

Submit the dated evidence and limitations for the [ARG-06 supplement register](ARG-06.md).
