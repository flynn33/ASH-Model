# Kylver G 88 · Two blind machine readings

[Protocol](transcription.md) · [Register](readings.json) · [Full measurements](machine.json) · [Historical comparison](history.md) · [Python](../../../../tools/runic/compare_machine.py)

**1 January 2027 · ARG-01 stage 2 · Review open**

Two machine readers located corresponding features closely enough for their reported uncertainty disks to overlap at all 15 matched landmarks. They disagreed about how to divide visible bands into straight segments. All three forms remain outside the accepted atlas. These measurements describe an image of one stone.

![Paired plots of all six submissions at the same pixel scale](machine.svg)

## How the readings were obtained

Each reader started in a separate session without the research conversation and received its own randomized, opaque-ID packet. Both saw the project name and knew the subject was an inscription. Both reported no recognition of the specific source. The credit file could identify it. Model training exposure is unknown. The sessions used the same model family, the same PNGs and similar tools. These are independent submissions under blinding, with potentially shared errors. They supply neither human replication nor a second object.

Source photograph by [Gunnar Creutz](https://commons.wikimedia.org/wiki/File:Kylverstenens_futhark-inskrift_1384-1385.jpg), [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). The diagram and geometric observations derived from the crops are provided under the same license. The diagram plots the submitted coordinates, with no averaging or angle correction.

Both submissions were locked and checked by SHA-256 before comparing them. The register preserves submission digests and UTC receipts. The curator had access to the packet key in advance. Readers received no key or reference measurements. The public export replaces opaque crop IDs with registered form IDs and sorts each set by form. The viewer field uses a common machine reader label in place of provider and model names. Viewer and software version details follow that label. The private originals retain the submitted IDs and ordering. Use fresh IDs and readers without access to these results for a repeat.

## What agrees and what needs review

Coordinates use the upper left crop pixel as (0, 0), x right and y down. The curator matched landmarks by visible role after lock. For a pair of points the test is Euclidean distance ≤ sum of reported radii. The radii are visual estimates. The matched subset excludes points without defensible counterparts. Overlap measures compatibility of locations and says nothing about the reliability of the radii or the connectivity of the drawing.

| Position | A / B segments | Compared landmarks | Largest distance | Decision |
|---|---:|---:|---:|---|
| 01 · f | 9 / 7 | 8 | 4.47 px | Both uncertain. Retain the gap and side mark alternatives. |
| 07 · g | 4 / 5 | 5 | 1.41 px | Both recorded four arms. Both leave the central contact open. |
| 11 · i | 1 / 2 | 2 | 6.00 px | The lower end agrees. Review visibility at the top and the proposed split. |

- **01**. Both locate the upper fork at (40, 60) and foot at (92, 201). A divides the top cap at a contact and includes a possible short stroke from (64, 65) to (74, 77). B has no matching stroke and records a gap from (82, 71) to (86, 68) on the longer arm. The gap boundaries and A's extra contact remain unmatched. No segment is inserted across the gap.
- **07**. A reports (35, 115) and B (36, 116) at the overlap. Both allow crossing and junction. The two readers agree that connectivity is unresolved. B alone splits the upper right arm at (61, 49). Pairing opposite outer tips for an angle diagnostic gives 37.431205° for A and 37.744083° for B, a difference of 0.313° rounded. These chords do not settle which arms connect. The [other images](history.md) use interior samples, so the estimators differ.
- **11**. A starts at (14, 30) and B at (14, 36), each with a 6 px radius. Both end at (21, 175). B reports an unknown interval above the tip and a possible gradual bend at (22, 129). A reports a single band and notes a departure from the chord. The earlier [partial-band calculation](correction.md) uses an interior section. It cannot settle this difference.

The next review needs image evidence for the side marks on 01, the upper right split on 07 and the proposed bend on 11. The pilot still needs a genuinely disputed junction and an adequately supported intact example. Continue screening within STONE-G88. Retain unresolved alternatives in the meantime.

## Does size change the information?

For a fixed set of measured endpoints let the origin be the componentwise minima and the span be the larger of width and height. Normalize the **whole form** with one positive divisor. Keep the original origin and span so the coordinates can be recovered.

$$
o=(\min_i x_i,\min_i y_i),\qquad D=\max(\max_i x_i-o_x,\max_i y_i-o_y),\qquad N(p)=\frac{p-o}{D}.
$$

If every point becomes $p'=sp+t$ with $s>0$, then $o'=so+t$ and $D'=sD$. Hence $N(p')=N(p)$ for every point whenever $D>0$. Applying the same scale to uncertainty radii preserves the overlap test. Relative segment lengths, angles and incidence survive this operation. Gaps and contact alternatives must travel with the coordinates. Absolute length requires the retained scale. A lone segment by itself carries no internal length ratio.

The script checks all six endpoint sets with exact rational arithmetic at factors 1/1000, 1/16, 1/8, 1/4, 1/2, 7/3 and 1000 plus translation (13, −5). All 42 comparisons agree. A separate resolution test scales the original coordinates about the crop origin and rounds to the nearest integer, ties to even.

| Distinct endpoint positions at 01 | Original | 1/8 rounded | 1/16 rounded | 1/1000 rounded |
|---|---:|---:|---:|---:|
| A | 10 | 10 | 9 | 1 |
| B | 10 | 10 | 8 | 1 |

At 1/16, distinct positions on 07 and 11 still remain separate. Rounding can change angles even before positions merge. This is a coordinate quantization experiment. It does not simulate lighting, line thickness or a camera. Uniform scaling is mathematically established for this representation. Whether different historical examples preserve the same features and whether a future ASH encoding preserves them remain open empirical and mathematical questions.

## Replay

From the checkout root with Python 3.12, the public comparison checks the export digest, case metadata, crop identities, support and reversible crop translation, including gaps and contact alternatives. It prints each matched distance and radius sum, both diagnostic angles and every rounding result. The optional final command also verifies the original submissions against the public export.

```sh
python3.12 -m tools.runic.compare_machine
python3.12 -m pytest -q tests/runic/test_arg01.py
python3.12 -m tools.runic.compare_machine --receipts /path/to/extracted/receipts
```
