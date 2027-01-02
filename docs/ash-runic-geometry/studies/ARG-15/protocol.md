# ARG-15 · Ordered junction protocol

**2 January 2027 · Version 1 · Exact geometry and development readings**

[Approved plan](../../plans/ARG-15.md) · [Input revision](https://github.com/flynn33/ASH-Model/commit/8c897050c237339c73e3c54a46b340c66674cee2)

This comparison uses published examples and known results. The anticipated failure of folded distances and the proposed witness placements informed the design. The new exhaustive counts will describe finite families of examples. No statistical threshold or historical confirmation applies.

## Comparisons

Keep direction spread, hull ratio and normalized length in every comparison. Add the incidence graph, then folded contact fractions, then replace the folded fractions by ordered fractions along each documented run. Require a single vertex correspondence respecting all incidences. Fold each internal contact individually by taking the smaller of its two distances to an end divided by run length. Ordered lists permit reversal of an entire run with its endpoint labels and attachments together.

Treat declared joins as nodes. An unconnected crossing supplies no shared node. Never pair ambiguous arms by angle alone. Suppress a degree-two point only on an exact uninterrupted straight subdivision. Preserve all input segments in the record. Retain empty lists on known runs and mark incomplete interpretations explicitly. For constructed examples the continuous sides, staves and crossings are given by design. Compare exact fractions with zero tolerance. Use all squared distances divided by squared diameter under an incidence-preserving vertex permutation as a separate full-geometry reference.

## Constructed sets

Compare every unordered pair **within** each of the following sets. Keep separate counts of equal descriptions, distinct drawings tied by each description, and equivalent drawings incorrectly separated.

- All ten digits from the existing seven-segment controls. Touching bar endpoints join. Continuous vertical bars pass through a branch.
- Side-four squares with one, two or three horizontal bars at distinct heights from 1/2 to 7/2 in steps of 1/2. Each bar joins both sides. Include all combinations.
- The same two full diagonal segments of a square, once crossing freely and once joined at their intersection.
- Open paths through (0,0), (a,0), (a,2), (4,2) for a = 1, 2, 3. Check whether changing a bend without any internal junction can escape every description.

Translation, rotation, reflection, uniform scaling, endpoint reversal and straight subdivision must preserve the descriptions. A disagreement with exact similarity in the direction of a false separation stops interpretation. Retain collisions even if a new descriptor could remove them.

## Kylver

Use the 15 recorded gap-free machine readings in the [length study](../ARG-01/length.md). Recheck the previous proofs. A disjoint triple stays disjoint at every refinement. Count 28 position comparisons and their 95 reader combinations separately. At the five repeated positions require one simultaneous construction for all eligible readers. Constrain every endpoint to its original closed pixel disk. Use the earlier common placements where possible. At 09 intersect the staves with the horizontal levels of the crossbar tips to exhibit exact incidence. For interior crossings on single-reader forms, try small parallel shifts of the segments through the saved marker. Validate each shift against both endpoint radii. These constructions leave the saved readings intact.

Record each declared graph alternative, including those without a complete path interpretation. A common construction under one choice proves possibility only. If no witness is found, require a proof covering every alternative for separation and otherwise return unresolved. Report how many repeated positions actually test internal junction order. Do not infer a historical contact from a diagram.

## Replay inputs

SHA-256 relative to the ARG-01 study directory. Independent review must check the exact examples and the positions under the endpoint rules. The release will include the source and replay instructions.

    e90348adfdc81630a6daa3cca2e343d469034dca23260f501391af626945636e  length.json
    76f8d7b3a932de8bdb17c0af96d5995f69ff08e185e849850c3b140713e4e7b3  positions.json
    ac73a68816575a230086b43ed1e4419870c7c6aa6c90123c575d235a114f8dae  bounds.json
    17c475addac8df9d9662c1ee40b63212061fa03bb79f9bec4d676a90c2c260dc  atlas.json
    b8d517b518655b1582b870bd57192abf7dabddd2840b7931cfe1aee2f5d6d17e  machine.json
    a594f075fd2ff22c6c56033c736b3cbb4e56f326cd919d7da0e881f9aff59ff2  control-pool.csv
