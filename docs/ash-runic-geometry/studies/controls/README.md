# What the constructed controls establish

**2 January 2027 · Methods rehearsal · No historical measurements in these tables**

[Research status](../progress.md) · [Protocol](protocol.md) · [Numerical results](results.json) · [Finite derivations](../finite-controls.md) · [Manifest](manifest.json)

The purpose of this exercise is to find failure modes before any primary glyphs are encoded. A set of 24 modern stars supplies fully known straight segments, an exact inverse and deliberate symmetry. It has no correspondence to any set of 24 historical identities. Separate artificial fixtures test operators and labels. No machine transcription, historical meaning or reserved observation was used to design these stars.

## A shared 9D projection can have an exact planar equivalent

The linear image of an edge from zero to a unit vector is a column of the matrix. Restricting the search to such edges makes the problem exactly equivalent to selecting distinct entries from the planar dictionary of those columns. The same loss applies to every assignment, so the minima and all ties must coincide. The [paired fits](fits.json) verify this for every target.

| Shared model | Cube edges before restriction | Available rays | Real coefficients | Assignments tried | Exact fits / 26 | Squared loss | Loss + coefficients |
|---|---:|---:|---:|---:|---:|---:|---:|
| 8D | 1,024 | 8 | 16 | 3,312 | 24 | 2 | 18 |
| 9D | 2,304 | 9 | 18 | 4,824 | 25 | 1 | 19 |
| 10D | 5,120 | 10 | 20 | 6,740 | 26 | 0 | 20 |
| Planar | — | 9 | 18 | 4,824 | 25 | 1 | 19 |

Each target uses up to three calibrated rays at a fixed origin. Every model returned an assignment for all 26 targets. The two extra targets include the ninth or tenth calibration ray. A larger dictionary reduces the raw loss here, while the registered coefficient penalty reverses the ordering. A future comparison needs constraints that a planar dictionary cannot reproduce for free, such as consistent nonzero starting vertices across a connected drawing. This exercise cannot distinguish physical dimensions.

## State representation, pairs and groups

The [encoder](../../../../tools/runic/arg02.py) preserves all 24 marked drawings without a duplicate. It rejects unsupported geometry. Coordinate 8 is a convention for these constructed examples only. Character strings in the [state catalogue](states.csv) and [pair audit](pairs.csv) preserve leading zeros. Import the state columns as text.

- Of 276 pairs, 74 meet the registered eligibility rule. Sixteen share an orbit, against a permutation mean of 14.8. The excess is 1.2 pairs. The inclusive tail is 1,344/5,040 or **4/15**, including 1,008 ties. It describes this constructed set alone.
- The [permutation vector](permutation-counts.json) uses lexicographic permutations of destinations for source coordinates 1 through 7. Bits 8 and 9 stay fixed. Both direct word comparisons and a second enumeration of the 30 distinct designs reproduce the counts.
- Grouping by ray count fails exact agreement with three distinct translates. Four of 84 within-group pairs have the required nonzero difference. All 9,465,511,770 group assignments are counted by the [dynamic program](../finite-controls.md).
- In the [frozen event set](events.json), five of eight three-way junctions have three distinct mutable colors. One falls on a Fano line, covering three of the 21 pairs. The inclusive tail is 4/5. [Every event and exclusion](incidence.json) remains visible.

## What can be recovered?

Each of 276 input pairs produced a drawing under each [overlay rule](overlays.csv). Union produced 148 distinct outputs and cancellation 156. The [path log](paths.csv) retains 480 non-root paths reaching 171 different states. Multiple paths can reach the same drawing.

| Perturbation | Trials | Unique recovery | Decoder rejection | Drawing outside the grid model |
|---|---:|---:|---:|---:|
| Flip one stored bit | 216 | 216 | 0 | 0 |
| Remove a ray | 48 | 0 | 40 | 8 |
| Add a ray | 144 | 0 | 144 | 0 |
| Move a tip one unit right | 48 | 0 | 0 | 48 |

[All trials](damage.csv) use the known original affine representative. Flipping one stored coordinate probes every possible single-bit error equally. Adding or removing a ray changes a feature **and** regenerates parity. Those two changes exceed the strict decoder’s one-bit recovery radius. Removing the last ray yields an empty drawing. A displaced tip no longer lies in the allowed dictionary. These results depend on the chosen representation and damage rules.

## Operators, labels and connectivity

The [operator and invented annotation checks](../finite-controls.md) include the two published reference pairs, 4,096 inverse checks and 65,536 composition checks. Of six synthetic trials, three abstain and two of the remaining three hit the correct state. Only one identifies a unique drawing. The label exercise uses invented columns to test agreement, dependence exclusions and joint permutations. It supplies no independent linguistic evidence.

All 24 stars fit the [canonical colored quotient](embeddings.json), the uncolored graph and a cyclic alternative coloring. Each center has one edge of every color in either coloring. With distinct prescribed colors, every star therefore has a fit. Stars alone provide no way to distinguish these targets. The tests also exercise a triangle, conflicting colors and excessive degree. A deterministic alternative coloring checks sensitivity to the target. Random coloring inference and matched historical graphs remain open.

## A missing stroke can have two equally compatible answers

[Protocol commit](https://github.com/flynn33/ASH-Model/commit/254b3e95e5230b5583669f839e2f31e6b8cc2c63) · [Forecast commit](https://github.com/flynn33/ASH-Model/commit/8e5a7177fa9b67b7a8433dacd29eccc4245b43bb) · [Masks](masks.json) · [Predictions](forecasts.json) · [Revealed answers](answers.json)

The mask generator sampled a neighbor independently for each case and retained four cases per visible direction. The answer file was kept outside the checkout until the predictions were published. Its salted digest was committed with the visible inputs and predictions. Both models used a single visible segment. The timestamp covers the whole prediction batch. The same workspace generated and scored the data, so the commit sequence demonstrates ordering without independent custody.

Every visible ray admits two adjacent completions. All 32 cases were ties under the nearest-pair baseline. The clockwise rule and the deterministic baseline each made 32 predictions, recovered 16 hidden strokes and missed 16. Both have coverage 1, precision 1/2, recall 1/2 and exact-case rate 1/2. Both succeeded on two cases and both failed on two. Each alone succeeded on 14. See the case-level results under **reconstruction** in [results.json](results.json). The scorer requires one known, nonempty answer and one prediction per method. Unknown historical restorations and abstentions require a different evaluation set. No revision was fitted after reveal.

## Reproduce the rehearsal

Use a fresh checkout, Python 3.12 and the pinned test dependencies. From the repository root run the following commands. Choose a nonexistent output directory for the optional rebuild.

~~~sh
python3.12 docs/ash-runic-geometry/verify_baseline.py
python3.12 -m tools.runic.arg06 --check
python3.12 -m tools.runic.arg06 --rebuild ../replayed-controls
python3.12 -m pytest tests/runic
~~~

The [replay](../../../../tools/runic/arg06.py) verifies the published input hashes, the answer commitment, the forecasts and ten regenerated outputs byte for byte. The manifest covers the control files, implementation, tests, canonical Python modules and reference data. It excludes itself and the repository certificate. All scores are exact. There are no fitted tolerances. The control drawings are original mathematical constructions. They use the repository’s code and reference data under its existing terms. No external image files are needed.

**Review and deviations.** A separate machine reviewer rebuilt all ten outputs from an isolated tree. Review found that an empty iterator bypassed the empty-drawing check and that reversed endpoints could prevent a deletion. Both edge cases now have regression tests. The change to the sealed helper in ARG-02 rejects empty iterators as well as empty lists. The forecast program and all predictions remain byte-identical to the sealed revision. Replaying after the fixes reproduced all ten output files unchanged. There is no human historical review in this rehearsal.
