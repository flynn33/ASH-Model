# ARG-09 · Fano plane incidence

[All plans](README.md) · [Roadmap](../ROADMAP.md)

**Open research · plan validated**

Test whether independently observed stroke triples recover Fano incidence beyond relabeling expectations.

The seven lines are guaranteed inside the code. Only observations defined before consulting line membership can test a geometric correspondence.

**Requires** — [ARG-03](ARG-03.md)

**Inputs** — ARG-03 feature traces, independent ARG-01 junctions and comparison symbols.

## Design decision

Count one event per registered junction occurrence. List distinct feature triples separately from their multiplicities. Recovering one line seven times covers only three feature pairs. The full incidence system covers all 21. Freeze the event file before attaching any line labels.

**Outside this phase** — Manufacturing triples from codewords or replacing failed triples by nearest valid lines. Attributing historical intent without independent source evidence.

## Work and acceptance

The task order below follows the prerequisites in the ledger. Each numbered step owns one requirement. The commands are future checks. Write each named test with its stage and keep earlier checks passing. The paths start at the [phase workspace](README.md#execution-contract).

### 1. Register an event rule

Define a documented junction event and map its incident segments to distinct mutable features without inspecting the line table. Specify treatment of repeated features, crossings, high valence and disputed segments.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-09/event-protocol.md`
- `repo/docs/ash-runic-geometry/studies/ARG-09/segment-map.csv`
- `repo/tools/runic/arg09.py`
- `repo/tests/runic/test_arg09.py`

**Acceptance**

- A crossing is excluded unless a junction is independently recorded.
- An ambiguous or unmappable event yields a coded exclusion.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg09.py::test_stage_1
```

### 2. Freeze the event inventory

Extract the events by object and form. Store source segment IDs, unordered triples, repeated occurrences, exclusions and a digest before evaluating membership. Retain empty source records.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-09/events.csv`
- `repo/docs/ash-runic-geometry/studies/ARG-09/event-lock.json`
- `repo/tools/runic/arg09.py`
- `repo/tests/runic/test_arg09.py`

**Acceptance**

- Triples contain three distinct positions from 1 through 7.
- No usable events leads to an uninformative result with recorded cause.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg09.py::test_stage_2
```

### 3. Measure incidence

Join accepted triples to the fixed line table. Count event hits, distinct lines and covered point pairs separately. Recount after each of the 5,040 global feature permutations with identical multiplicities.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-09/incidence.csv`
- `repo/docs/ash-runic-geometry/studies/ARG-09/event-null.json`
- `repo/tools/runic/arg09.py`
- `repo/tests/runic/test_arg09.py`

**Acceptance**

- A repeated line increases hit frequency without adding new line coverage.
- All seven synthetic lines cover exactly 21 distinct pairs.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg09.py::test_stage_3
```

### 4. Repeat on independent material

Score reserved variants and matched angular symbols using the locked rule. Compare per-object and pooled results, including sensitivity to ambiguous junctions and clustered repetitions.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-09/event-replication.csv`
- `repo/docs/ash-runic-geometry/studies/ARG-09/incidence-report.md`
- `repo/tools/runic/arg09.py`
- `repo/tests/runic/test_arg09.py`

**Acceptance**

- Comparison groups use identical eligibility rules and report their event counts.
- A single prolific object cannot be described as independent replication.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg09.py::test_stage_4
```

### 5. Replay and release ARG-09

Recreate the phase outputs in a clean temporary directory. Compare all rows, rejection reasons and declared tolerances with the saved files. Record upstream commits, protocol, commands, input hashes, deviations and the supported conclusion. Write a release manifest and review note. Refresh the proof certificate from the checkout and independently compare the rebuilt certificate before handoff.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-09/release-manifest.json`
- `repo/docs/ash-runic-geometry/studies/ARG-09/review.md`
- `repo/tools/runic/arg09.py`
- `repo/tests/runic/test_arg09.py`
- `repo/proofs/computational-certificate.json`
- `repo/proofs/computational-certificate.md`

**Acceptance**

- Independent replay accounts for every ARG-09 case and flags a deliberately altered record.
- The finite baseline and repository certificate still agree with the checkout.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg09.py tests/test_local_verification.py::test_rebuilt_proof_matches_committed_certificate && python3.12 docs/ash-runic-geometry/verify_baseline.py
```

## Risks and response

| Risk | Likelihood / impact | Prevention | If observed |
|---|---|---|---|
| Code membership defines the observations. | medium / high | Lock the event list before the join. | Discard circular observations and require fresh material. |
| One event appears in multiple editions. | medium / medium | Use source and segment keys. | Collapse duplicate witnesses and repeat counts. |
| Frequent hits are mistaken for full coverage. | low / high | Publish incidence and coverage separately. | Qualify claims using missing line and pair lists. |

## Verification and rollback

Start with a minimal valid case for each step, then inject a counterexample. In particular, test this failure mode — Code membership defines the observations. Check each acceptance criterion against the saved rows and independently recompute the final totals. Missing evidence is an explicit outcome. A missing required check is a failed verification.

Withdraw the ARG-09 release and identify downstream runs by its input and output digests. Keep the failed run and diagnosis outside the candidate release. Restore only the phase-owned changes from the last accepted revision, refresh the certificate and rerun the baseline. Discard circular observations and require fresh material. If a held-out answer was exposed, reserve new material for confirmation.

## Handoff

Submit the dated evidence and limitations for the [ARG-06 supplement register](ARG-06.md).
