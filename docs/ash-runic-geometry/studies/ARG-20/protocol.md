# ARG-20 · Intersection angles in corrected straight-segment geometry

**2 January 2027 · Version 1 · Exploratory geometry**

[Plan](../../plans/ARG-20.md) · [Input revision](https://github.com/flynn33/ASH-Model/commit/4e27fe1cf16e7b2acf78286c05d51baf66691f82)

The prior placements, limits and the Tiwaz sensitivity result informed this design. The controls are designed examples. There is no population estimate, tuned tolerance, historical test or bit selection. Register before enumerating the families or testing new placements.

## Published drawings

Use every reading and alternative in ARG-15 witnesses.json. Keep one row per declared contact per reading, including redundant straight subdivisions. A reading with no contacts has an empty list. Keep every incomplete interpretation visible. Work in the original crop frame (pixels, x right, y down). Use only the corrected coordinates. Preserve the raw observations, radii, segment IDs, contacts and gaps. Use no images or withheld objects.

From a contact emit a ray toward each distinct end of each incident segment other than the contact itself. Reject an off-segment contact, collapsed segment or overlapping rays. Sort around the point. Store successive angles as exact dot and signed determinant pairs up to common positive scale. Include reflex sectors. Degrees are for display only. A straight degree-two subdivision contributes no bend. A through crossing has the same rays as the corresponding junction but a separate connection record. Never infer a continuation from a near alignment.

Test invariance under translation, positive uniform scale including the nine ARG-01 factors, rotation, reflection, endpoint reversal and straight subdivision. Transform radii with scale. A cyclic list may start anywhere and a whole-drawing reflection reverses sense. Do not mirror different contacts independently in a comparison of an entire drawing. No length enters as an absolute feature.

## Explicit alternatives

At Kylver 07 test whether one common X of two perfectly straight lines can meet all four machine readings at once. Match tips by quadrant. Check all three pairings. B and C each have an extra point on the upper right arm. Preserve its order on the segment. Demand one center, four common tips, exact incidence and the original closed disks. Keep the published four-arm placement regardless of the outcome. Collinearity in a new construction is an imposed constraint, never a historical decision. At 17 check the sectors adjacent to the stem and the remaining sector using the earlier endpoint bounds.

For the conditional X at 07 use the opposite outer chords. At 09 use the two angles of the crossbar with the staves. At 10 and 24 use the two complete intersecting runs. Compare the smaller angles of supporting lines pairwise, including the two ends at 09. For repeated positions require simultaneous agreement across the same readers as ARG-15. Bound rotations from endpoint disks, allowing independent endpoints for outer bounds. Seek a common angle for both ends at 09 and the intersections at 10 and 24. Publish exact placements if possible, without snapping any recorded angle. Keep interior markers fixed and move shared endpoints together. Report separation only with a strict bound, compatibility only with a checked construction, otherwise unresolved. An overlap of bounds alone is insufficient. Search may suggest rational coordinates. All decisions require exact checks.

## Constructed comparisons

Count unordered pairs within each family. Record the number tied by each description, the false ties against exact similarity, and false separations. Stop on any false separation. Restrict the first family to equal numbers of rays.

- One contact. Four rays from the origin to (±10,0) and (0,±10), plus every subset of the eight tips (±3,±4) and (±4,±3). Compare the ARG-15 baseline with the unordered smaller angles between all pairs of rays, the unordered adjacent sectors and the cyclic sectors separately, retaining the baseline at each step. The two axes are continuous. Exact similarity must carry outer tips to outer tips. Check all eight symmetries of the square.
- Several contacts. A rectangle of width 4 and height 12 has inward unit branches from the left side at heights 2, 4, 6, 8 and 10. Permute the five vectors (1,0), (3/5,±4/5), (4/5,±3/5) once each. Compare pooled sectors, the sequence of unsigned local openings up to reversal, and the sequence relative to one common direction along the side. Check exact similarity by matching the corners and all branch tips together. Reversing the side reverses the order and flips all vertical signs at once.

The baseline retains direction spread, hull ratio, relative total length, graph and ordered contact fractions. Within each stratum even the corresponding relative branch lengths agree. Keep the ARG-15 stepped paths as a negative control for angle sufficiency. Use rational arithmetic with zero decision tolerance. Independently replay the cyclic lists by another angle calculation, verify the constructions against original supports and check the family counts by a second enumeration. Publish code, checks, inputs, exclusions, unresolved outcomes and a release inventory.

## SHA-256 inputs relative to studies

    f28ba7b28f4b5beabdda5fdcadfbdd2369d997dc1d0ae07d3c1f7ebae8e09c80  ARG-15/witnesses.json
    17c475addac8df9d9662c1ee40b63212061fa03bb79f9bec4d676a90c2c260dc  ARG-01/atlas.json
    b8d517b518655b1582b870bd57192abf7dabddd2840b7931cfe1aee2f5d6d17e  ARG-01/machine.json
