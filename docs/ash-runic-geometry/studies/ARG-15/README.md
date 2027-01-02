# ARG-15 · Where branches meet

**2 January 2027 · Complete for the registered controls and Kylver development sample**

[Protocol committed before the run](https://github.com/flynn33/ASH-Model/blob/6cee21ff16160f94ebd3b95b20ce0ca49d346454/docs/ash-runic-geometry/studies/ARG-15/protocol.md) · [All comparisons](comparisons.csv) · [Runs and junctions](runs.csv) · [Witness placements](witnesses.json)

**Ordering the contact positions resolved the last 20 false ties among 63 squares.** It still missed two differences between stepped paths. All five repeated Kylver positions admit a common drawing within the reported endpoint limits. None of those five common drawings has multiple internal junctions on one straight run. The test of order itself therefore comes from the constructed controls.

![Two squares with the same nearest-end ratios and different crossbar spacing, and two stepped paths that remain tied](contacts.svg)

## What the measurements retain

The [original three scores](../ARG-01/length.md) describe direction spread, hull area and total length relative to diameter. At each step retain those scores. Next require the same graph of connections. For a branch joining a straight run at fraction $u$ from one end, the folded description stores $\min(u,1-u)$. The ordered description stores the full sequence $u_1,\ldots,u_k$ with each branch attached. Reversing the run replaces that sequence by $1-u_k,\ldots,1-u_1$. A single vertex correspondence must respect every branch and both ends.

The fraction is a ratio of collinear lengths. Translation, rotation, reflection and positive uniform scaling preserve it. Splitting a straight run at extra points leaves the fraction unchanged when those redundant points are suppressed. Moving a bend off the line can change the description.

### Equal descriptions among constructed pairs

Each column counts ties. The final column gives the exact number of pairs related by a similarity that preserves the graph, allowing reflection. It uses all squared vertex distances divided by squared diameter under one graph correspondence. Such distances determine centered coordinates up to an orthogonal transformation, since double centering the squared distances and multiplying by −1/2 recovers their Gram matrix. This checks the complete finite drawings independently of the summaries.

| Set | Pairs | Three scores | Add graph | Add folded positions | Use ordered positions | True similarities |
|---|---:|---:|---:|---:|---:|---:|
| Ten digits | 45 | 4 | 2 | 2 | 2 | 2 |
| Squares with bars | 1,953 | 826 | 826 | 48 | 28 | 28 |
| Crossing and junction | 1 | 1 | 0 | 0 | 0 | 0 |
| Three stepped paths | 3 | 3 | 3 | 3 | 3 | 1 |
| **Total** | **2,002** | **834** | **831** | **53** | **33** | **31** |

All 31 true similarities stayed together. Subtraction gives **803, 800, 22 and 2 false ties** in succession. The counts include every pair within each set. They describe these controls only. The many pairs from the square family share drawings and heavily influence the totals.

### Why the square test works

The horizontal bars join the two vertical sides of a side-four square. Their heights are chosen from seven half-unit levels. For one, two or three bars there are respectively 7, 21 and 35 drawings. For fixed bar count the three scores and the graph are constant. The left illustration compares heights (1, 1.5) with (1, 2.5). Folding gives (1/4, 3/8) on both sides of both drawings, but the fractions of side length between branches are 1/8 and 3/8.

For any positive number of distinct full parallel bars in the interior, the list on one side determines every bar height after fixing side length. Its whole reversal produces a reflection. Thus this description distinguishes every such square up to similarity. On the seven-level grid the one-, two- and three-bar groups have 3, 9 and 16 distinct reflection pairs.

### Why the stepped paths still tie

For any $0<a<4$, connect $(0,0),(a,0),(a,2),(4,2)$ in order. Horizontal and vertical lengths sum to 4 and 2, total length is 6, squared diameter is 20 and doubled hull area is 8. Hence

$$
D=4/9,\qquad H=2/5,\qquad R^2=9/5.
$$

All are paths with two bends and no internal branches. Their edge lengths are $a,2,4-a$. For $0<a\leq2$ the shortest length divided by diameter increases strictly with $a$. Infinitely many inequivalent shapes therefore survive even the ordered description. In the finite set, 1 and 3 are related by a half-turn. Both tie falsely with 2. Relative lengths of individual runs are a candidate for a future test.

## What the Kylver evidence supports

The [15 eligible machine readings](../ARG-01/positions.md) and endpoint disks are unchanged. The code replays the [three-score proofs](../ARG-01/length.md). Adding requirements cannot erase an existing gap, so all 28 position pairs, covering 95 cross-position reading pairs, remain separated. This is inherited evidence. The new question is whether one joint placement survives for all readers of each repeated position.

| Position | Readings | One possible interpretation |
|---|---:|---|
| 06 | 2 | Two extra points in D land exactly on the two arms. The main bend remains. |
| 07 | 4 | All four arms meet at their ends. The extra points in B and C subdivide the same arm. |
| 09 | 2 | A crossbar joins the two staves at fractions 31/76 and 82/145 from the top. |
| 11 | 2 | One common straight segment. |
| 17 | 2 | A stem and two arms meet at one endpoint. |

All ten within-position reading pairs agree at those simultaneous placements, even under the full-distance check. The common construction at 09 takes D's staves and intersects them with the horizontal levels 93 and 121. The new crossbar endpoints are $(769/76,93)$ and $(7793/145,121)$. Both lie inside both readers' allowed disks. The earlier common score placement did not require the tips to lie exactly on the staves.

There are **24 combinations of contact choices summed across readings**. Seventeen have complete constructions here. Four alternatives at 07 leave crossing paths unpaired. Three at 09 lack a documented continuation through a stave. These seven remain unresolved. At the single-reader positions 10 and 24 both graphs survive. At 22 only the recorded joins apply. No drawing was selected as an approved historical form. Conditional collinearity of an extra point does not invalidate a reader's original bend or establish the way it was carved.

## Reproduce

From the repository root with Python 3.12 and the pinned test environment, run

~~~sh
python3.12 -m tools.runic.arg15 --check
python3.12 -m tools.runic.plot_arg15 --check
python3.12 -m pytest tests/runic/test_arg15.py
~~~

The [comparison driver](../../../../tools/runic/arg15.py) checks the protocol digest and inputs. The [geometry code](../../../../tools/runic/junction_order.py) uses exact rational positions and radical sums. The [placement checks](../../../../tools/runic/arg15_kylver.py) retain the original run IDs, endpoints, radii and alternatives through the linked inputs. No tolerance is fitted. Use `--rebuild ../replayed-junctions` instead of `--check` for a new output directory.

In the comparison table 1 means equal and 0 means separated. The repeat rows use a simultaneous all-junction witness. For between-position rows the placement check supplements the universal separation proof. In the run table `bars-23` means levels 2 and 3 in eighths, and an empty list means no internal junction in that run. Consult the witness file for unresolved assignments. Only constructed assignments have run rows.

A separate machine review used the raw submissions and independent enumeration to check all 2,107 comparison rows at the stated placements. The [regression tests](../../../../tests/runic/test_arg15.py) also derive the control answers directly from each family's symmetries. No fresh historical samples, exclusions or feature choices entered this study.
