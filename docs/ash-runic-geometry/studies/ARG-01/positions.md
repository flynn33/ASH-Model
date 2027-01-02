# Can two Kylver positions give the same scores?

**ARG-01 · 2 January 2027 · Exploratory development study**

[Exact results](positions.json) · [Proofs and coordinates](positions-math.md) · [Python replay](../../../../tools/runic/positions.py) · [Earlier endpoint study](bounds.md)

**Yes. Three pairs of positions can match exactly on both direction spread and hull ratio.** The other 25 pairs stay separated throughout the reported endpoint limits. At all five positions with more than one eligible machine reading, the readers can reach a common pair of scores.

The two measures capture useful differences, but they cannot uniquely identify these forms. At 10 a line crosses a long stem. At 17 two branches meet the stem at its tip. Even with the crossing held at its marked location and the fork kept together, the two shapes can have identical scores.

![Three pairs of corrected Kylver forms at equal diameter. Each pair has the same direction spread and hull ratio under allowed movements.](positions.svg)

These are constructed examples within the reported disks. The original coordinates remain in [machine.json](machine.json) and [atlas.json](atlas.json). Resizing either drawing uniformly preserves the scores.

## Which comparisons count?

The [preceding objective](https://github.com/flynn33/ASH-Model/blob/62983109153049307c5fd57ea17c36403d66939d/docs/ash-runic-geometry/studies/ARG-01/bounds.md#what-this-means-for-ash) specified recorded, gap-free Kylver readings. Of 28 machine readings on this stone, 15 qualify. The [results](positions.json) list all 13 exclusions with their reasons. There are eight positions, each represented by every qualifying reader. No photograph, new tracing, historical interpretation or ASH label enters the calculation.

Direction spread $D$ measures variation among segment directions. Hull ratio $H$ measures twice the area of the convex hull divided by the squared distance between the two farthest endpoints. Both are [unchanged by uniform scaling, turning, mirroring or exact straight-line subdivision](invariance.md).

- **Separated** means every combination of readers across the two positions has a strict gap in at least one score under the [endpoint rules](bounds-plan.md). No permitted placement can close that gap.
- **Collision** means at least one combination admits two placements with exactly the same $(D,H)$. Matching each score separately is insufficient.
- **Unresolved** means neither proof is available. In particular, overlap between outer intervals does not prove a collision.

This is a conservative test of whether any eligible reading of one position can be confused with any eligible reading of another. Using a single average or retaining only values shared by all readers would hide some possibilities. Separately, the within-position test requires **all** readers at that position to reach the same score pair.

## All 28 position pairs

Each cell compares the row with the column. **D** or **H** identifies a score sufficient on its own for all combinations. **Both** means either one suffices on its own. **Match** links to an exact construction. Blank cells omit duplicate and same-position pairs.

| Position | 07 | 09 | 10 | 11 | 17 | 22 | 24 |
|---|---|---|---|---|---|---|---|
| 06 | D | D | D | Both | Both | H | [Match](positions-math.md#06-and-24) |
| 07 | | [Match](positions-math.md#07-and-09) | H | Both | H | Both | D |
| 09 | | | D | Both | H | Both | D |
| 10 | | | | Both | [Match](positions-math.md#10-and-17) | Both | H |
| 11 | | | | | Both | Both | Both |
| 17 | | | | | | Both | Both |
| 22 | | | | | | | H |

The [previous outer limits](bounds.json) already separate 16 position pairs. After inspecting them, we bounded the two ratios more tightly on the **same disks**. This separates nine more. For example, all four readings of 07 have $D \le 22005/65536$, while 24 has $D \ge 22017/65536$. The guaranteed gap is just $3/16384$. Rounding the scores to three decimal places could conceal it.

| Comparison set | Total | Separated with earlier limits | Separated now | Collision | Unresolved |
|---|---:|---:|---:|---:|---:|
| All position pairs | 28 | 16 | 25 | 3 | 0 |
| Excluding the single-line position 11 | 21 | 9 | 18 | 3 | 0 |
| Only positions with repeated readings | 10 | 6 | 9 | 1 | 0 |
| Individual readings across positions | 95 | 62 | 84 | 5 | 6 |

The sensitivity rows reuse the same data. These counts describe possible and impossible matches on one source. They do not estimate a classification accuracy or the probability of seeing a match.

### How three position pairs produce five reader matches

| Positions | Reader combinations with a construction | Common $D$ | Common $H$ |
|---|---|---:|---:|
| 06 and 24 | C/E, D/E | 690512/1572269 | 50371/87841 |
| 07 and 09 | D/C | 1654326/7111079 | 1319212/2549893 |
| 10 and 17 | D/E, D/F | 127684/445269 | 55702/193205 |

**All six unresolved reader comparisons occur at 07 and 09.** Of the eight combinations, B/D is separated, D/C has the construction above, and the rest remain open. One example suffices to disprove separation for the pair of positions.

There is a specific limitation at 09. In reader C’s saved segments the crossbar stops just short of one stave. In the constructed example it intersects both. The existing model keeps interior contact annotations separate from the endpoint calculation. Whether 07 and 09 can match while preserving every intersection remains open. The two other collisions suffice to demonstrate the loss of information in the two scores.

## Can repeated readings agree?

The ten comparisons here include readers from different packets of the same crop. Before placing segments in the same frame, the replay checks matching crop digests. The four readers of 07 account for six of the ten comparisons, all witnessed by one common geometry.

| Position | Readers | Common $D$ | Common $H$ | Construction |
|---|---|---:|---:|---|
| 06 | C, D | 2026/4271 | 1013/1985 | Two arms with two extra subdivision points in D |
| 07 | A, B, C, D | 41484/153049 | 18886/32609 | [Four common arms](bounds.md) |
| 09 | C, D | 25658/137367 | 12079/26773 | Move C to D’s submitted segments |
| 11 | A, D | 0 | 0 | Each reading has a single straight segment |
| 17 | E, F | 4808/19199 | 2084/8535 | Identical submitted segments |

At 10, 22 and 24 only one reader qualifies. Repeatability there is untested. The constructions at the other five positions establish that agreement is possible within the disks. They do not establish that the nominal readings agree or identify a preferred correction.

## Implication for ASH and next objective

Keep $D$ and $H$ as descriptive measurements. Neither their scale invariance nor these within-position agreements establish a unique ASH encoding. The [disputed-junction requirement](transcription.md#reconciliation-and-export) remains open. The historical pilot criteria are unchanged and DIE-377 stays reserved.

Next, test **total corrected segment length divided by endpoint diameter** as a third measurement. Count each submitted segment once, retaining overlap multiplicity. Use the same readers, disks and grouping. Check invariance and within-position agreement first. Then ask whether any of the three collisions can still occur with all three scores equal. A change at one displayed placement alone cannot establish separation. This candidate was chosen after seeing the results and remains exploratory.

## Reproduce the results

Run at the repository root with Python 3.12. Only the last line needs pytest.

```sh
python3.12 -m tools.runic.score_bounds --check
python3.12 -m tools.runic.positions --check
python3.12 -m tools.runic.positions --pair 07-09
python3.12 -m tools.runic.positions --witness
python3.12 -m tools.runic.plot_positions --check
python3.12 -m pytest tests/runic
```

[positions.json](positions.json) retains each earlier and revised interval, each reader decision, exclusions and exact construction parameters. The earlier path intervals remain as originally reported. New constructions can reach additional values. The [diagram](positions.svg) rounds only for display.

The Kylver coordinates derive from [Gunnar Creutz](https://commons.wikimedia.org/wiki/File:Kylverstenens_futhark-inskrift_1384-1385.jpg) under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). The revised drawings use corrected straight segments, allowed endpoint movements and uniform scaling. See [source and reuse notes](scaling.md#sources-and-reuse).
