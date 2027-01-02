# ARG-23 · What angles determine

**2 January 2027** · [Plan](../../plans/ARG-23.md) · [Protocol](protocol.md) · [Reproduction files](manifest.json)

**The angles recovered every relative direction. Only the single straight segment at 11 had a unique shape up to similarity.** For each of the other seven positions, two drawings preserve all contact angles and incidence while differing in proportions.

The machine reconstruction covered 17 complete assignments across 8 corrected positions. The 2 assignments at 11 were determined and the other 15 admitted multiple shapes. The remaining 7 of 24 assignments lack a specified continuation at a crossing. They remain unscored. Repeated readings and graph choices are alternatives for one position.

![Three pairs of drawings with identical angles but different proportions](counterexamples.svg)

Each row uses the same orientation and scale on both sides. The right column shows alternative solutions of the angle equations. Only the left column enters as fixed input.

| Position | Complete | Unresolved | Free parameters after angles | First sufficient ratio count | Shape from angles |
|---|---:|---:|---:|---:|---|
| 06 | 2 | 0 | 1 | 1 | multiple |
| 07 | 4 | 4 | 3 | 3 | multiple |
| 09 | 2 | 3 | 4 | 5 | multiple |
| 10 | 2 | 0 | 3 | 3 | multiple |
| 11 | 2 | 0 | 0 | 0 | determined |
| 17 | 2 | 0 | 2 | 2 | multiple |
| 22 | 1 | 0 | 1 | 1 | multiple |
| 24 | 2 | 0 | 7 | 7 | multiple |

**Why closure matters.** Position 22 has four pieces. Closing the loop requires the horizontal and vertical displacements to sum to zero. These two independent equations and the removal of scale leave one free parameter. The squared length ratio of pieces 0 and 1, 2501/4489, fixes it. Position 24 has eight pieces and no such loop. Seven parameters remain, whether the crossing permits switching or continuing straight only.

At 09 the first two squared ratios compare piece 0 with pieces 1 and 4. Dividing them already gives the comparison of 1 and 4, so the third entry supplies no new constraint. This explains why four parameters require five entries **in this order**. Counts refer to the first sufficient prefix of a fixed list. There is no claim of optimality. A free parameter counts a possible continuous change after removing translation, rotation and scale. All allowed reflections act on the whole drawing.

## Calculation

1. [Anonymous packets](angle-inputs.json) retain run order, free crossing labels and cyclic sectors. Number vertices by first appearance and pieces by successive pairs in run order, starting at zero. Each ring begins at its lowest piece index. A triple gives the piece and the reduced dot and determinant pair for the turn to the next outgoing ray. A free crossing constrains both lines at the same geometric point while each path stays on its own run.
2. [Directions](directions.csv) start at (1, 0) for the first piece. Complex multiplication propagates each turn. Comparing every second route with the first checks consistency. A disconnected control leaves an unknown relative rotation. An inconsistent quadrilateral records its conflicting paths.
3. Write each piece as a positive multiple of its recovered direction. Fix the first multiple to 1 and sum along a spanning tree. Each remaining edge imposes two closure equations. Rational elimination gives the remaining freedom. A second calculation fixes the endpoints of piece zero and imposes parallelism directly on vertex coordinates. Both calculations must agree on dimension at each step.
4. Only after computing the angle-only dimension does the solver use the [separate scoring key](freedom.json). A unique solution must reproduce every squared vertex distance divided by squared diameter. Otherwise start from the known feasible placement and perturb one free coefficient, halving the change as needed. Distinct multisets of normalized distances rule out every vertex correspondence. Check every witness against all intended angles, incident rays, ordered runs, positive lengths, crossing permissions and absence of additional contacts. An unsuccessful search cannot establish uniqueness.
5. Add squared length ratios in lexicographic piece order, incident pairs first, including pieces meeting at free crossings. Positivity selects one sign for the exact ratio of coefficients after correcting for direction-vector lengths. Each prefix with residual freedom retains a second solution. The first full-rank prefix must recover the scoring key up to similarity.

## Controls and interpretation

The stepped paths with outer lengths (1, 3), (2, 2) and (3, 1) have one angle packet. With the middle piece fixed at 2, the squared outer-to-middle ratios are 1/4 and 9/4 for the two reversed paths. Both are 1 for the central step. The joined and free X differ in allowed travel. A redundant subdivision of a straight segment supplies no shape information.

Translations cancel in every displacement. Rotation and positive uniform scaling preserve all reduced angle pairs and length ratios. Reflection conjugates the directed turns together. Reversing every run relabels the pieces and reverses their directions together. Removing a straight subdivision restores the original edge. Every complete case and constructed example is replayed at the nine registered scales and under the other five transformations. The evidence file contains the scoring keys, accepted placements, prefix checks and diagnostic controls. These results describe the supplied drawings and constructed examples only.

## Reproduce

Run from the repository root with the pinned Python 3.12 environment.

~~~sh
python3.12 -m tools.runic.geometry.arg23 --check
python3.12 -m tools.runic.geometry.arg23 --rebuild ../replay23
python3.12 -m pytest tests/runic/test_arg23.py
~~~

[Driver](../../../../tools/runic/geometry/arg23.py) · [Exact solver](../../../../tools/runic/geometry/recover.py) · [Tests](../../../../tests/runic/test_arg23.py)
