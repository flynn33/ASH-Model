# Which evidence is available for the next studies?

**2 January 2027 · ARG-01 · Development inventory**

[Sequence records](sequences.csv) · [Family assignments](splits.csv) · [Identity decisions](review.csv) · [Pair exclusions](pair-exclusions.csv) · [Junction search](junction-review.md)

The 52 machine records cover 12 of the 24 catalogue identities in the two development families. Each measurement belongs to a particular reader, view and form. None is an approved primary. The other 12 identities have no machine reading in that inventory. The [review](review.csv) retains all 24 slots and the [pair register](pair-exclusions.csv) gives both reasons for excluding each of the 276 possible unordered pairs. These are design exclusions made before any historical encoding. There is no empirical orbit count or null probability to report.

## Sequence evidence

The [catalogue](README.md) supplies the order and token for each of the 48 slots in the two development rows. Respect the punctuation and damaged readings of the specified editions. Position numbers by themselves do not establish a grouping or an identity match across objects.

- [Gotlands runinskrifter, G 88, p. 134](https://rundata.info/pdf/sveriges-runinskrifter/G_88.pdf#page=3) describes A as running rightward and descending slightly, with no separators. Keep only positions 1–24. A partition after 8 and 16 here would be an analytical proposal. Local reversals do not reverse the row.
- [Västergötlands runinskrifter, Vg 207, pp. 374–376](https://rundata.info/pdf/sveriges-runinskrifter/Vg_207.pdf#page=2) reads the row counterclockwise from the lower left. Eight points follow 08. Four survive near the damage preceding 17, with original count uncertain. Six follow the final sign. The two unidentified slots at 15 and 16 stay open. The observed dots can support a boundary without making their missing neighbors legible.

The edition descriptions are reported evidence. The table contains no inferred dividers. Position 24 has the token **o** at Kylver and **d** at Grumpan. The earlier exploratory comparison by position therefore cannot be treated as replication of a single identity.

## Context separated from geometry

[relations.csv](relations.csv) records four short, exploratory lexical entries from Bruce Dickins, ed. and trans., [*The Anglo-Saxon Runic Poem*](https://en.wikisource.org/wiki/Runic_and_Heroic_Poems_of_the_Old_Teutonic_Peoples/The_Runic_Poems/The_Anglo-Saxon_Runic_Poem), lines 1–3, 16–18, 59–62 and 71–73. The dates in this table refer to the 1915 edition. The entry IDs follow poem order only. The English descriptions summarize those stanzas. A later Old English poem cannot on its own establish the meaning of a mark on either early inscription. No transformation is asserted by these entries, no category has two independent labels, and no entry was joined to a state. The geometry pipeline never reads this table.

## Allocation and selection

STONE-G88 and DIE-260 remain development families, including every derivative drawing, crop, mask and repeated view of each object. The two printed rows also share a publication. They cannot furnish independent cross-publication evidence. The existing catalogue links both DIE-377 entries to one family. Its geometry remains reserved. No independent replication or prediction split has been filled. A single reserved family cannot fill both roles independently.

After a successful pilot, assess provenance and visibility before any geometric score. Require two independent readings of the same supported paths, consistent visibility, reconciled contact decisions, reversible edits and review. Prefer a documented direct record with measurable uncertainty to a derivative or reconstruction. Preserve tied alternatives for review. Exclude unresolved primaries. The pilot still needs **opposing exclusive decisions at the same identified intersection**, as detailed in the [search record](junction-review.md). No item is promoted by this inventory.

## A limit on three-score identification

[The three measurements](length.md) separate the eight included Kylver positions. The same measurements can miss genuine differences between angular shapes.

![Digits 2, 3 and 5 share all three scores. Two squares with different crossbar heights also share all three scores.](angular-controls.svg)

**Different connections.** The [ten-digit pool](control-pool.csv) uses the common-cathode digit masks in Klaus Schmidt, [MECE336, lecture 9, seven-segment truth table](https://mece336.cankaya.edu.tr/uploads/files/MECE336_L9_handout.pdf#page=7). The coordinates here are our own. Use a one-by-two rectangle split halfway up with seven unit bars, no spacing, and join matching endpoints. Count a junction where degree exceeds two. This model describes line segments, without asserting electrical connections in a physical display. The 45 digit pairs include four equal triples. The groups are {2, 3, 5} and {6, 9}. A 3 has a three-way connection while a 2 has none. Both have three horizontal units, two vertical units, the same hull and the same diameter.

**Different proportions with the same connectivity.** In a square of side four, draw a horizontal segment joining the sides at height $t$ from the top, with $0<t<4$. Split each side at its junction. The horizontal and vertical length totals are 12 and 8 at every height. The double area is 32, squared diameter 32 and total length 20. Thus

$$
D=2(12)(8)/20^2=12/25,\qquad H=1,\qquad R^2=20^2/32=25/2.
$$

Changing $t$ from 1 to 2 moves both junctions from quarter points to midpoints. A similarity preserves midpoint incidence, so these drawings cannot be made equal by translating, turning, reflecting or uniformly scaling. The whole interval $0<t\le 2$ gives distinct similarity classes with identical triples. This is why a fourth measurement of relative junction placement would be informative.

These diagnostic controls were chosen after the Kylver results. They have no oblique runs and lack matched primary counterparts. The matched comparison required by ARG-04 remains open.

## Replay

From the repository root, use the recorded Python environment. The first two commands use only the standard library.

~~~sh
python3 -m tools.runic.source_review
python3 -m tools.runic.angular_controls
python3 -m tools.runic.junction_review --check
python3 -m pytest tests/runic/test_source_review.py tests/runic/test_junction_review.py
~~~

The replay checks the catalogue digests, builds sequence and family assignments, counts each numeric record once, recomputes the exclusions and tests both counterexamples. Verification of a textual interpretation still requires consulting the linked edition.
