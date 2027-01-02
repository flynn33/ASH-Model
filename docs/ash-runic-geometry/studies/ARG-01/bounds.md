# How far can the corrected endpoints move before two readings disagree?

**ARG-01 · 2 January 2027 · Exploratory development study**

[Comparison rule](bounds-plan.md) · [Full results](bounds.json) · [Python replay](../../../../tools/runic/score_bounds.py) · [Mathematical bounds](bounds-math.md)

**In 12 of 26 pairs of machine readings we can place the endpoints within their reported limits so that both scores agree exactly.** In one pair the scores must differ. The other 13 pairs remain unresolved. All five pairs marked recorded and free of explicit gaps admit simultaneous agreement. Those five pairs come from just four positions on one object, Kylver.

Between Kylver and Grumpan, 10 of 32 comparisons of the submitted segments derived from photographs give incompatible scores. The remaining 22 are unresolved. Every Grumpan reading in this group carries an uncertainty flag. A missing line can change both scores, so **the evidence leaves the proportions of the historical inscriptions open**.

## What agreement means

[Direction spread](invariance.md) $D$ measures how much the lines point in different directions. The hull ratio $H$ is twice the area enclosed by the convex hull of the endpoints divided by the square of their largest separation. Both survive uniform resizing, rotation, mirroring and exact subdivision of a straight line. Moving an endpoint within its reported disk can change either value.

We used the same [seven numeric inputs](scaling.md#which-inputs-were-scaled) as [revision e3eb3ff](https://github.com/flynn33/ASH-Model/commit/e3eb3ff4db1981d7c54339cba848e0ca85421f6c). The 52 machine readings contain 241 corrected straight segments. The six partial corrections and three grid controls lack endpoint radii and stay outside this analysis. No new photographs or readings were needed.

| Decision | Evidence required |
|---|---|
| Attainable | A permitted placement for each reading gives the same value. A joint result requires the two values to agree at once. |
| Separated | Rigorous outer limits for at least one score have a positive gap. |
| Unresolved | Neither result has been proved. Overlap of outer limits alone is insufficient. |

Attainability is a statement of possibility. Even exact equality of both scores can hide differences in geometry, connectivity and handedness. The radii describe allowed movement without assigning a probability to any position.

## Kylver 07 · Four readings admit one geometry

![Four corrected Kylver readings with uncertainty disks, the common straight segments and close views of two moved subdivision points](kylver-witness.svg)

Use reader A’s center (35, 115) and four tips (12, 27), (70, 34), (12, 196) and (67, 199). B and C each supplied an extra endpoint on the upper-right arm. Keep those points. Move them one fifth and one third of the way from (70, 34) to the center, respectively.

| Reader | Extra point on the common arm | Squared displacement | Squared radius |
|---|---|---:|---:|
| B | (63, 251/5) | 136/25 | 25 |
| C | (175/3, 61) | 58/9 | 36 |

The [construction](../../../../tools/runic/kylver_witness.py) checks every incident endpoint. A and D retain four segments. B and C retain five. All four give **$D=41484/153049$ and $H=18886/32609$**. The reported central crossing and junction alternatives both remain available. These are four readings of a single source.

## Results by comparison

Each three-number cell gives **attainable / separated / unresolved**. The last column requires simultaneous agreement. The drawings and repeated views stay separate throughout.

| Source and position | Pairs | Direction alone | Hull alone | Both together |
|---|---:|---:|---:|---:|
| Two readers of the same packet | 26 | 21 / 1 / 4 | 21 / 1 / 4 | **12 / 1 / 13** |
| Grumpan in two views | 16 | 7 / 2 / 7 | 10 / 3 / 3 | 0 / 3 / 13 |
| Kylver and Grumpan 07 | 16 | 4 / 0 / 12 | 4 / 4 / 8 | 0 / 4 / 12 |
| Kylver and Grumpan 17 | 8 | 0 / 4 / 4 | 0 / 6 / 2 | 0 / 6 / 2 |
| Kylver and Grumpan 24, exploratory | 8 | 4 / 0 / 4 | 2 / 0 / 6 | 0 / 0 / 8 |
| Printed drawings 07 | 4 | 0 / 0 / 4 | 0 / 0 / 4 | 0 / 0 / 4 |
| Printed drawings 17, with additional proof | 4 | 0 / 0 / 4 | 0 / 4 / 0 | 0 / 4 / 0 |

These 82 comparisons reuse endpoints, readers and source material. They are descriptive checks. The [first comparison](comparison.md) and [second view](second-view.md) retain their original exclusions. No extra historical samples, pilot approvals or changes to the criteria follow.

### How to reproduce all 12 simultaneous agreements

| Construction | Pairs within packets |
|---|---|
| Identical saved segments | E/F at Kylver 17 |
| Same four arms, retaining the extra endpoints | A/B and C/D at Kylver 07 |
| Same two arms after subdivision | C/D at Kylver 06 |
| Straighten a two-segment bend within the disk, giving both scores zero | A/B and C/D at Kylver 11 |
| One reading can reach its partner’s full set of segments in the same crop | C/D at Kylver 09 and 10, E/F at Kylver 22, G/H at Grumpan 24, I/J at printed Grumpan 07 and 17 |

For 06, place C’s two arms from (25, 22) through (5, 41) to (32, 66). D can use the same arms with extra points at (20, 107/4) and (37/2, 107/2), one quarter and one half along their respective runs. The resulting $D=2026/4271$ and $H=1013/1985$ satisfy both readings. These are constructed possibilities. The original endpoints remain unchanged.

### Where agreement fails

**Two readers, Grumpan 17.** Reader H retained one run, so both scores are zero under every allowed movement. G retained four runs with two gaps. Even the conservative bounds give $D\geq 0.01925$ and $H\geq 0.42303$ for G. The endpoint disks alone cannot reconcile the submitted line sets. Both readers marked the form uncertain.

**Two objects.** At 07 all four separations involve reader L, who entered only two runs with a gap. At 17 both Kylver readings separate from Grumpan G, H and K. Both comparisons with L are unresolved. At 24 none of the eight combinations settles the joint question. Some incompatible readings even come from the same object in different views. This limits what a score difference can establish about the objects.

**Printed position 17.** The initial hull intervals overlap. A [follow-up calculation](bounds-math.md#printed-position-17) bounds the area and diameter together instead of varying them independently. It separates every printed Kylver reading from every printed Grumpan reading.

| Whole drawing | Reader I | Reader J |
|---|---:|---:|
| Kylver 17, upper limit on $H$ | 2056/5949 | 11/32 |
| Grumpan 17, lower limit on $H$ | 137/324 | 1758/4105 |

The smallest guaranteed difference is $137/324-2056/5949=16541/214164>0.07723$. Thus uniform resizing alone cannot make these submitted drawings coincide. Both Kylver readers split the stem and marked the drawing uncertain. J marked an unknown continuation on Grumpan. The earlier three-run comparison still abstains. At printed 07 the earlier result concerned the outer-tip angle, a different measurement.

## What this means for ASH

Keep both scores as exploratory descriptors. A reliable feature would also have to distinguish different forms, survive uncertainty and generalize across source families. The Kylver examples show that agreement is possible. The Grumpan example shows why the included segments must be justified separately. No ASH bit, orbit, acceptance threshold or historical intent is inferred here.

**Next objective.** Test whether the two scores can distinguish different positions using the same endpoint rules. Start with Kylver’s recorded, gap-free readings. Report every between-position collision or separation and keep repeated readings of one position together. Keep the [disputed-junction requirement](transcription.md#reconciliation-and-export) open and DIE-377 reserved.

## Replay

Run from the checkout root with Python 3.12. Only the last command needs pytest.

```sh
python3.12 -m tools.runic.score_bounds --check
python3.12 -m tools.runic.score_bounds --case G/VG207-R-17
python3.12 -m tools.runic.score_bounds --case D/G88-A-06 --move kylver06
python3.12 -m tools.runic.score_bounds --case B/G88-A-07 --move kylver07
python3.12 -m tools.runic.score_bounds --case B/G88-A-11 --move 25
python3.12 -m tools.runic.score_bounds --case D/G88-A-09 --move partner
python3.12 -m tools.runic.plot_kylver_witness --check
python3.12 -m pytest tests/runic
```

In [bounds.json](bounds.json), each record includes the saved score, outer limits, attained interval, and the two placement IDs that reach its ends. Pass an ID to `--move` with the reading key. Joint examples are ordered left then right in each comparison. Placement 0 is the original reading. See the [derivations and limitations](bounds-math.md) for interpretation.

The figure uses Kylver geometry derived from [Gunnar Creutz](https://commons.wikimedia.org/wiki/File:Kylverstenens_futhark-inskrift_1384-1385.jpg) under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/), with uncertainty disks and constructed endpoint movements. The [source and reuse notes](scaling.md#sources-and-reuse) cover the other inputs.
