# ARG-22 · Repeated turns on shared runs

[Protocol](protocol.md) · [All pairs](recurrences.csv) · [Paths](paths.json) · [Symmetries](symmetries.json) · [Controls](order-controls.csv)

**Only 22–24 meets the eligibility rules across all alternatives.**
The two drawings share no exact two-turn pattern. All resolved comparisons also
lack a shared pattern, including the partial evidence for 09. Its three unresolved
assignments prevent a definitive comparison. The other 27 pairs remain unscored.

| Decision across 28 pairs | With contact roles | Angles alone |
|---|---:|---:|
| Robust match | 0 | 0 |
| Eligible without a match | 1 | 1 |
| At least one confirmed empty position | 22 | 22 |
| Unresolved | 5 | 5 |
| Conditional | 0 | 0 |

Only the role-sensitive comparison supplies labels to ARG-24. There is no
positive pair to compare against the single negative.

## Why the graph matters

At 24, joining the crossing allows two extra two-turn paths and two extra
three-turn paths. The two new exits are along the two rays of the other line.
The geometry is unchanged. At 22 the fourth edge returns to the start, so the
full tour appears once under simple cycles.

| Position | Complete | Unresolved | Two turns | Three turns | Simple cycles |
|---|---:|---:|---|---|---|
| 06 | 2 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| 07 | 4 | 4 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 | 0 / 0 / 0 / 0 |
| 09 | 2 | 3 | 4 / 4 | 0 / 0 | 0 / 0 |
| 10 | 2 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| 11 | 2 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| 17 | 2 | 0 | 0 / 0 | 0 / 0 | 0 / 0 |
| 22 | 1 | 0 | 4 | 0 | 1 |
| 24 | 2 | 0 | 3 / 5 | 2 / 4 | 0 / 0 |

Slash-separated counts are per complete assignment in the order listed in `paths.json`.
Repeated readings and alternatives contribute one position. The count of repeated
role-sensitive patterns within individual assignments is 0. This includes
0 pairs related by a whole-drawing symmetry and
0 pairs sharing an edge.

## Constructed order check

All 120 permutations have one unordered inventory of local sectors. Each ordering
admits 24 two-turn paths. The five attachments and two corners on the long side
give 21 endpoint pairs. The other three sides each give one path. These produce
**52 distinct multisets of role-sensitive two-turn patterns**
and 52 when roles are dropped.
Of 18 role-sensitive two-turn patterns, 6
are present in every permutation. A whole reflection preserves the profile.
Reversing only the vertical tilt of branch two in the initial order changes the profile.
That diagnostic is separate from the 120 permutations.

**The patterns still lose order information.** As a descriptive check, compare
the complete path inventory against the two possible frame correspondences
from ARG-20. The unique side with five attachments can only keep its
orientation or reverse it together with all five tilts. Among 7,140 pairs,
56 are equivalent and all of these tie. Another 64 pairs tie
without being equivalent. For example, order 0 and order 16 interchange the
two pairs of slanting branches while keeping the first branch horizontal.
The ambiguity remains when three-turn paths and cycles are included.
See `false_ties` in the control summary for every such pair.

All control matches belong to the constructed frame. The space-separated entries
in the multiplicity field in `order-controls.csv` follow Python permutations of the fixed ARG-20 branch
order, starting at zero. Each entry counts occurrences in that ordering.
`orders` counts orderings with any occurrence, `repeated_in` counts those with
at least two. The control summary in `paths.json` separates edge overlap and symmetry.

## Reading and checking the files

A path uses the shortest window around the first and last nonzero turns, retaining all
straight passages in between. Return to the start ends traversal. Simple cycles are
listed separately with one start and traversal. A role describes a ray at a turn.
Degree two is a bend, an opposite ray gives a through line and other rays are branches.
Every turn stores incoming and outgoing roles followed by the primitive signed dot and
determinant. To align a path to its key, reverse traversal if indicated, reflect the
whole sequence if indicated, then rotate a cycle by the recorded offset. Vertices,
path IDs and symmetry IDs start at zero. Piece indices are one-based run and span.
The vertex lists in `symmetries.json` map to the same local indices in `paths.json`.

A robust key occurs in every assignment of both drawings. Possible and unique lists
use the union of resolved cases only. Negative labels require nonempty support in
every assignment on both sides with no shared pattern. A confirmed empty side rules
out an eligible comparison even when the other side has unknowns. An unresolved
assignment has null evidence. No missing path is completed by inference.

Machine checks use independent edge traversal and the cosine rule with signed triangle
area. Each one-piece connector is checked against ARG-21. Products of turns reproduce
the terminal bearing, including one full turn for each simple cycle. Opposite angles,
supplements, sector sums and closed-path turning sums are geometric identities.
They receive no independent recurrence credit.

Translation cancels in endpoint differences. Uniform scaling and rotation multiply
both entries of each angle key by the same positive factor. Reflection flips every
determinant together. Reversing a path exchanges its roles, reverses the turn order
and flips signs. Redundant subdivisions disappear before extraction. All complete
graphs and a control frame passed the registered transformation checks.

Run `python3.12 -m tools.runic.geometry.arg22 --check` from repository root.
Use `--rebuild NEW_DIRECTORY` for a fresh copy.
