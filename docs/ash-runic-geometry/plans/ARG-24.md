# ARG-24 · Does ASH preserve an angular relationship?

**After ARG-22 and ARG-23** · [Roadmap](../ROADMAP.md#next-research-phases) · [Finite mathematics](../MATHEMATICS.md) · [Replay rules](README.md#execution-contract)

**Question.** Does a fixed encoding put drawings that share a linked turn pattern in the same ASH orbit more often than comparable drawings without the pattern? Keep the geometry test separate from the ASH calculation.

## 1. Freeze the target and the representation separately

Lock the [ARG-22](ARG-22.md) pair table and its hash before computing any orbit. A positive pair shares a robust, non-imposed two-turn pattern. A negative pair has eligible paths on both drawings and no shared pattern in any supported assignment. Exclude uncertain labels and list their reasons. Do not substitute another relation when either group is empty.

Use this first **candidate** for the eight payload bits. Evaluate each predicate within one drawing after suppressing redundant subdivisions. Each bit records existence. Use exact vertices and directions, never display degrees.

| Coordinate | Predicate |
|---|---|
| 1 | A degree-two bend with smaller ray angle below 90° |
| 2 | A degree-two bend with smaller ray angle above 90° and below 180° |
| 3 | A perpendicular pair of geometric rays at the same point, including a free crossing |
| 4 | A three-ray contact with a straight continuation |
| 5 | A contact with at least three rays and a reflex sector |
| 6 | A contact with two distinct pairs of opposite rays |
| 7 | Two distinct parallel supporting lines |
| 8 | A cycle in any connected component of the stroke graph |

Use geometric rays for local angles, including both lines at a free crossing. Use graph connectivity for degree-two bends and cycles. Coordinate 8 keeps closure fixed under translation by an ASH codeword. This models comparisons within the same closure class. It is a declared modeling choice. The first seven predicates describe local openings, incidence and relative direction. Their numbering is a testable convention. Do not reorder them after inspection.

For a missing required fact return unknown. Keep one word per supported alternative and declare a unique word only if every relevant alternative is resolved and agrees. Append coordinate 9 by XOR of the eight bits. Check [ARG-23](ARG-23.md) variants, the allowed whole-drawing transformations and graph-dependent outcomes. Publish coverage, per-bit variation, state collisions and the number of distinct resolved words **before** orbit scoring. A collision can be informative about information loss. Never count it as a successful translation.

## 2. Run the finite comparison

For each eligible pair use two checks of a common orbit, equality of minimum representatives and membership of the XOR difference in the canonical 16 words. Disagreement stops interpretation. Retain the full count of 28 position pairs, including ineligible, ambiguous and colliding pairs.

For the primary contrast require equal bit 8 and exactly $k=3$ or $4$ differing coordinates among 1–7. Other differences cannot distinguish the proposed labelings under the [exact comparison](../MATHEMATICS.md#4-a-quantitative-control-for-the-glyph-study). Within each $(b_8,k)$ group with both positive and negative pairs compute

$$
T_g = \frac{\text{same-orbit positives}}{\text{positives}}
      - \frac{\text{same-orbit negatives}}{\text{negatives}} .
$$

Use the unweighted mean over those fixed groups. Show all denominators. If none qualify, report **no informative contrast**. If the statistic is constant under relabeling, report **no label discrimination**. Both are valid endpoints.

Apply each of the 5,040 permutations of bits 1–7 globally to the entire table, keeping 8 and 9 fixed. Publish the observed difference, exact rank and fraction at least as large, including ties. Check the 30 distinct line sets and their 168-fold multiplicities. These are finite comparisons on the declared drawings. No population inference follows from the rank.

## 3. Check the machinery independently

Use the [256 constructed stars](../studies/ARG-20/protocol.md#constructed-comparisons) for a separate arithmetic check. In the order specified by `INNER` in [controls.py](../../../tools/runic/angles/controls.py), index the optional ray slots by eight occupancy bits. This diagnostic should enumerate all 256 parity-completed words and 16 admissible orbits. It tests a different map. Keep it out of the rune table.

Check all eight symmetries of the outer square. Under a change of frame test whether the slot permutation preserves the code as a set. A frame that moves coordinate 8 to a mutable slot cannot preserve that invariant. Never choose the best orientation to report a hit. Compare the [ARG-18 planar subset calculation](../studies/ARG-18/equivalence.md) whenever using a projected path. Identical planar and binary answers give no evidence favoring a dimension.

## 4. Decision and handoff

Publish `feature-map.json`, `states.csv`, `orbit-pairs.csv`, `relabelings.csv` and `limitations.md`. Include the [worked positive and negative controls](../MATHEMATICS.md#worked-controls). Independently replay the count using syndromes. A positive contrast motivates a prediction test. A loss, tie or absent contrast stays visible. Continue the geometry arm of [ARG-25](ARG-25.md) in every case. Never revise the map on these outcomes and score it as the same experiment.
