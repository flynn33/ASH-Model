# ARG-10 · Runic operators

[All plans](README.md) · [Roadmap](../ROADMAP.md)

**Open research · plan validated**

Determine whether a translation learned on one independently defined pair predicts a second pair.

A difference between two states is easy to calculate. A predictive operator must be admissible and transfer to a new input without using its answer.

**Requires** — [ARG-03](ARG-03.md)

**Inputs** — ARG-03 frozen states, independent relation labels, training pairs and sealed targets.

## Design decision

For two independent pairs (x,y) and (z,w), publish the forecast w = z + (x + y) before opening w. Score only code-admissible nonzero translations as transfer hits. The equality of two arbitrary differences alone does not establish code membership.

**Outside this phase** — Treating reversals as replication or changing the code to fit a difference. Attributing historical intent without independent source evidence.

## Work and acceptance

The task order below follows the prerequisites in the ledger. Each numbered step owns one requirement. The commands are future checks. Write each named test with its stage and keep earlier checks passing. The paths start at the [phase workspace](README.md#execution-contract).

### 1. Define independent applications

Register a relation using evidence external to binary differences. Split pairs by shared identities and provenance. Specify direction, collision policy, admissible inputs and a nearest-shape baseline.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-10/pair-design.csv`
- `repo/docs/ash-runic-geometry/studies/ARG-10/operator-protocol.md`
- `repo/tools/runic/arg10.py`
- `repo/tests/runic/test_arg10.py`

**Acceptance**

- No held-out pair is a reversal or dependent copy of a training example.
- Each prediction has a permitted input list that excludes the target state.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg10.py::test_stage_1
```

### 2. Derive and freeze operators

Compute c as the binary sum of the two training states. Test code membership and record the generating message. Distinguish zero, forbidden and competing differences. Commit the selection rule and operator table.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-10/operators.csv`
- `repo/docs/ash-runic-geometry/studies/ARG-10/operator-lock.json`
- `repo/tools/runic/arg10.py`
- `repo/tests/runic/test_arg10.py`

**Acceptance**

- Both reference fixtures return the expected membership decisions.
- A zero difference is recorded as a collision and cannot support transfer.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg10.py::test_stage_2
```

### 3. Predict before revealing outputs

For every reserved input z publish the state z+c or an abstention. Test the composition of accepted operators by addition and check each inverse. Retain all candidate drawings for a predicted state only after predictions are sealed.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-10/predictions.csv`
- `repo/docs/ash-runic-geometry/studies/ARG-10/composition.json`
- `repo/tools/runic/arg10.py`
- `repo/tests/runic/test_arg10.py`

**Acceptance**

- Applying c twice returns z and every admitted prediction keeps coordinate 8.
- One prediction or a recorded abstention exists per scheduled trial before reveal.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg10.py::test_stage_3
```

### 4. Score transfer

Join sealed outputs to revealed targets. Compare exact state matches, unique drawing matches and coverage with shuffled pairings and the frozen nearest-shape rule. Preserve wrong predictions and multiple inverse images.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-10/transfer.csv`
- `repo/docs/ash-runic-geometry/studies/ARG-10/controls.json`
- `repo/tools/runic/arg10.py`
- `repo/tests/runic/test_arg10.py`

**Acceptance**

- A state hit with two candidate drawings is ambiguous for identification.
- Shuffling preserves the declared dependency groups and fixed denominators.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg10.py::test_stage_4
```

### 5. Replay and release ARG-10

Recreate the phase outputs in a clean temporary directory. Compare all rows, rejection reasons and declared tolerances with the saved files. Record upstream commits, protocol, commands, input hashes, deviations and the supported conclusion. Write a release manifest and review note. Refresh the proof certificate from the checkout and independently compare the rebuilt certificate before handoff.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-10/release-manifest.json`
- `repo/docs/ash-runic-geometry/studies/ARG-10/review.md`
- `repo/tools/runic/arg10.py`
- `repo/tests/runic/test_arg10.py`
- `repo/proofs/computational-certificate.json`
- `repo/proofs/computational-certificate.md`

**Acceptance**

- Independent replay accounts for every ARG-10 case and flags a deliberately altered record.
- The finite baseline and repository certificate still agree with the checkout.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg10.py tests/test_local_verification.py::test_rebuilt_proof_matches_committed_certificate && python3.12 docs/ash-runic-geometry/verify_baseline.py
```

## Risks and response

| Risk | Likelihood / impact | Prevention | If observed |
|---|---|---|---|
| A difference is accepted on weight alone. | medium / high | Require canonical code membership. | Retain it as a rejected operator. |
| A reversed example leaks its answer. | medium / medium | Group undirected identities before splitting. | Remove contaminated transfers and declare remaining coverage. |
| A target guides operator selection. | low / high | Time-stamp operators before scoring. | Invalidate that trial and reserve new targets. |

## Verification and rollback

Start with a minimal valid case for each step, then inject a counterexample. In particular, test this failure mode — A difference is accepted on weight alone. Check each acceptance criterion against the saved rows and independently recompute the final totals. Missing evidence is an explicit outcome. A missing required check is a failed verification.

Withdraw the ARG-10 release and identify downstream runs by its input and output digests. Keep the failed run and diagnosis outside the candidate release. Restore only the phase-owned changes from the last accepted revision, refresh the certificate and rerun the baseline. Retain it as a rejected operator. If a held-out answer was exposed, reserve new material for confirmation.

## Handoff

Release the reviewed evidence to [ARG-11](ARG-11.md). Submit the dated evidence and limitations for the [ARG-06 supplement register](ARG-06.md).
