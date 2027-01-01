# ARG-13 · Adinkra correspondence

[All plans](README.md) · [Roadmap](../ROADMAP.md)

**Open research · plan validated**

Test incidence and color-preserving embeddings of observed stroke graphs into the canonical Adinkra quotient.

The quotient has 16 vertices and eight coordinate colors. A resemblance to its drawing is insufficient to establish a graph correspondence.

**Requires** — [ARG-03](ARG-03.md)

**Inputs** — ARG-03 form IDs, ARG-01 normalized graphs, src/ash_model/adinkra.py and the canonical specification.

## Design decision

The uncolored quotient is complete bipartite because each of eight vertices on one side has eight distinct neighbors on the other. For simple graphs, an uncolored embedding can therefore reflect little beyond feasibility of a bipartition with at most eight vertices on each side. Report color consistency as a separate constraint.

**Outside this phase** — Inferring matrix signs from unsigned strokes or altering the quotient to admit a glyph. Attributing historical intent without independent source evidence.

## Work and acceptance

The task order below follows the prerequisites in the ledger. Each numbered step owns one requirement. The commands are future checks. Write each named test with its stage and keep earlier checks passing. The paths start at the [phase workspace](README.md#execution-contract).

### 1. Rebuild the reference graph

Puncture coordinate 8 and enumerate the quotient by the resulting code. Recover adjacency by coordinate flips, then verify the published color permutation against the matrix graph.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-13/quotient.json`
- `repo/docs/ash-runic-geometry/studies/ARG-13/color-key.csv`
- `repo/tools/runic/arg13.py`
- `repo/tests/runic/test_arg13.py`

**Acceptance**

- The graph has two parts of eight vertices and 64 undirected edges.
- Each vertex has one neighbor in each color and every edge crosses the partition.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg13.py::test_stage_1
```

### 2. Construct source graphs

Define vertices at recorded endpoints and junctions. Freeze the color assignment, handling of crossings, segmentation, orientation, repeated edges and missing colors without consulting successful embeddings.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-13/graph-protocol.md`
- `repo/docs/ash-runic-geometry/studies/ARG-13/graphs.json`
- `repo/tools/runic/arg13.py`
- `repo/tests/runic/test_arg13.py`

**Acceptance**

- A crossing without a junction introduces no adjacency.
- An uncolored graph stays in its own analysis and cannot count as a colored hit.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg13.py::test_stage_2
```

### 3. Verify embeddings and obstructions

Search for injective vertex assignments preserving all edges, bipartition and declared colors. Independently replay witnesses. Distinguish logical impossibility from search interruption or missing evidence.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-13/mappings.json`
- `repo/docs/ash-runic-geometry/studies/ARG-13/obstructions.csv`
- `repo/tools/runic/arg13.py`
- `repo/tests/runic/test_arg13.py`

**Acceptance**

- A reference subgraph embeds and a triangle is rejected by bipartiteness.
- Repeated target vertices or an edge of the wrong color invalidate a witness.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg13.py::test_stage_3
```

### 4. Compare constrained controls

Apply the same solver to matched angular forms and valid random colorings. Preserve one edge per color at each vertex, document sampling support and distinguish equivalent global color permutations.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-13/color-controls.csv`
- `repo/docs/ash-runic-geometry/studies/ARG-13/graph-results.md`
- `repo/tools/runic/arg13.py`
- `repo/tests/runic/test_arg13.py`

**Acceptance**

- Invalid recolorings are rejected before scoring.
- Unresolved searches, colored and uncolored fit rates have distinct denominators.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg13.py::test_stage_4
```

### 5. Replay and release ARG-13

Recreate the phase outputs in a clean temporary directory. Compare all rows, rejection reasons and declared tolerances with the saved files. Record upstream commits, protocol, commands, input hashes, deviations and the supported conclusion. Write a release manifest and review note. Refresh the proof certificate from the checkout and independently compare the rebuilt certificate before handoff.

**Evidence**

- `repo/docs/ash-runic-geometry/studies/ARG-13/release-manifest.json`
- `repo/docs/ash-runic-geometry/studies/ARG-13/review.md`
- `repo/tools/runic/arg13.py`
- `repo/tests/runic/test_arg13.py`
- `repo/proofs/computational-certificate.json`
- `repo/proofs/computational-certificate.md`

**Acceptance**

- Independent replay accounts for every ARG-13 case and flags a deliberately altered record.
- The finite baseline and repository certificate still agree with the checkout.

```sh
cd repo && python3.12 -m pytest -q tests/runic/test_arg13.py tests/test_local_verification.py::test_rebuilt_proof_matches_committed_certificate && python3.12 docs/ash-runic-geometry/verify_baseline.py
```

## Risks and response

| Risk | Likelihood / impact | Prevention | If observed |
|---|---|---|---|
| Per-glyph color choices guarantee a fit. | medium / high | Lock a single observational rule. | Discard tuned assignments and test only the uncolored question. |
| A timeout looks like a proof of impossibility. | medium / medium | Store termination reason and witness. | Return an unresolved status for incomplete search. |
| Random colors break graph constraints. | low / high | Check degree by color after each draw. | Reject invalid draws and disclose limited null support. |

## Verification and rollback

Start with a minimal valid case for each step, then inject a counterexample. In particular, test this failure mode — Per-glyph color choices guarantee a fit. Check each acceptance criterion against the saved rows and independently recompute the final totals. Missing evidence is an explicit outcome. A missing required check is a failed verification.

Withdraw the ARG-13 release and identify downstream runs by its input and output digests. Keep the failed run and diagnosis outside the candidate release. Restore only the phase-owned changes from the last accepted revision, refresh the certificate and rerun the baseline. Discard tuned assignments and test only the uncolored question. If a held-out answer was exposed, reserve new material for confirmation.

## Handoff

Submit the dated evidence and limitations for the [ARG-06 supplement register](ARG-06.md).
