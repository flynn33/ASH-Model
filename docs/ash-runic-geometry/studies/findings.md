# What the angles tell us

**ASH Runic Geometry · ARG-21 through ARG-25 · 2 January 2027**

**Given the connections and the order of contacts, the angles recovered every relative stroke direction in all 17 complete interpretations.** Seven of the eight corrected positions could still change proportions without changing a single angle. The tested ASH rule supplied no additional prediction.

[Interactive diagrams](angles.html) · [Fixed data](../plans/geometry-inputs.json) · [Study protocols](../plans/README.md) · [Roadmap](../ROADMAP.md)

## 1. A shared line carries information

![Both drawings have the same two smaller angles, but only the left drawing has parallel staves](ARG-21/examples.svg)

Both ends measure 53.13° in both drawings. The staves on the left are parallel. Reversing the tilt of one stave on the right preserves the two smaller angles, the relative lengths and the connections.

In 300 comparisons of 25 constructed crossbars, separate angle measurements tied 52 pairs. Keeping a common direction along the bar separated 24 of them. All 28 remaining pairs were similar under a whole-drawing transformation. This is a controlled demonstration. Only three fixed positions have multiple contacts on one run, and their graphs differ. [Linked-angle results](ARG-21/README.md)

## 2. Directions leave room for different shapes

![Pairs with identical angles and different proportions](ARG-23/counterexamples.svg)

The top row shows the crossbar, the middle row a loop and the bottom row a chain. Moving along a fixed direction can change the relative lengths without changing the angles. Position 22 gives a precise example. Closing its four sides leaves one free proportion. Specifying the squared length ratio of the first two sides as **2501/4489** selects the corrected shape up to similarity.

The calculation used 15 existing machine readings of eight positions. Seventeen graph assignments were complete and seven remained unresolved. Repeated readings, graph alternatives and changes of scale contribute no additional positions. The same decisions survived all nine registered scale factors, rotation, reflection, translation, endpoint reversal and straight subdivision. [Reconstruction and exact witnesses](ARG-23/README.md)

## 3. The same crossing can support different paths

At 24, treating the intersection as a crossing gives three two-turn paths. Allowing a change of stroke gives five. The geometry stays fixed. The proposed ASH encoding assigns the same state to both, so it loses this distinction.

| Two-turn comparison across eight positions | Position pairs |
|---|---:|
| A member has no eligible path in any assignment | 22 |
| Unresolved graph choices prevent a decision | 5 |
| Eligible, with no match | 1 |
| Robust match | 0 |

Only 22 and 24 were fully comparable. Their two-turn patterns differed even after dropping contact roles. With only one eligible pair, a broader absence of recurring patterns remains unproven. In a separate constructed test, 120 branch orderings produced 52 distinct collections of two-turn patterns. Even after including longer paths and cycles, 64 dissimilar pairs shared the same collection. This makes the placement of turns along a run worth preserving. [Path comparison](ARG-22/README.md)

## 4. What ASH added

Six positions had unambiguous, distinct states. Of their 15 pairs, only 17 and 24 shared an orbit. Position 17 has no two-turn path, so the orbit match cannot corroborate a repeated turn. With no positive pair the planned association statistic is undefined. [Encoding and all 5,040 relabelings](ARG-24/limitations.md)

## 5. The forecast test

The [predictions](https://github.com/flynn33/ASH-Model/commit/1d2c6904e2ee7b807e7ab37665feb0360b49c5a8) were published before an independent machine verifier disclosed the answers. These are constructed chains, separate from the eight positions. A point requires a single correct direction. Ties and abstentions score zero.

| Hidden ending | Cases | Local frequencies | Ordered angles | Ordered angles with ASH |
|---|---:|---:|---:|---:|
| Repeated sequence | 6 | 0 | 0 | 0 |
| Reversed sequence | 7 | 0 | 1 | 0 |
| All six endings allowed per prefix | 48 | 0 | 6 | 0 |
| **Total** | **61** | **0** | **7** | **0** |
| **Equal weight per family** | | **0%** | **8.93%** | **0%** |

The local method always tied because reflections balance the signed counts. The ordered method therefore improved the registered score. Six hits came from groups where any single choice earns one hit. Only one of 13 structured cases was uniquely correct. The test gives little evidence of predictive skill.

The ASH rule lacked a unique reference for 20 of 21 distinct visible chains. It rejected every candidate on the last one. All 5,040 coordinate orders produced zero unique hits. The result measures a coverage failure. It leaves the broader ASH hypothesis open. [Scores, ceilings and independent replay](ARG-25/report.md)

## Where to look next

Keep each turn attached to its place on the run and record explicitly whether switching is permitted. A useful next test would try to separate the 64 known false ties, then evaluate the rule on fresh constructed drawings. A prediction study would also need a baseline capable of choosing a single direction and a reference rule with measurable coverage. These are proposals for new tests.

## Reproduce the five studies

Use Python 3.12 with the repository dependencies and the source package installed. From the repository root, run each command with `--check` to compare the published files or substitute `--rebuild NEW_DIRECTORY` for a fresh copy. Each study has an input inventory, a registered protocol, a release manifest and machine checks.

~~~sh
python3.12 -m tools.runic.geometry.arg21 --check
python3.12 -m tools.runic.geometry.arg22 --check
python3.12 -m tools.runic.geometry.arg23 --check
python3.12 -m tools.runic.geometry.arg24 --check
python3.12 -m tools.runic.geometry.arg25 --check
~~~
