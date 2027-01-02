# Kylver G 88 · Can independent readers recover the same geometry?

[Protocol](transcription.md) · [Registration and receipt digests](readings.json) · [Original readings](machine.json) · [Development atlas](atlas.json) · [Python replay](../../../../tools/runic/reconcile.py)

**1 January 2027 · ARG-01 stage 2 remains open**

Position **17** meets the screen for an intact visible mark. Both readers placed the four landmarks on exactly the same pixels, with three straight runs ending at one junction. Position **01** supplies the damaged case. The remaining requirement is a contact where one reader explicitly reports a crossing and the other explicitly reports a junction. No matched contact in these screens produced that disagreement. No form has been selected for ASH encoding.

**Scale matters when coordinates are rounded.** Normalized geometry survives uniform resizing exactly. At one-eighth scale, 8 of the 28 submitted geometries can lose at least one distinct endpoint depending on the grid offset. The [scale calculation](#how-much-can-a-reading-shrink) gives an exact bound for each reading.

![Submitted straight segments grouped by position with shared coordinates and gap boundaries marked](reconciliation.svg)

## What the readers agreed on

The six machine readers worked in separate sessions in three pairs. Each pair received the same unannotated image crops in separately randomized order with opaque identifiers. The first pair read three crops. The second pair repeated those three and screened four more. After that screen left both continuity and conflicting connectivity unresolved, the third pair screened four further positions. These were sequential development decisions. Each follow-up registration fixed its cases and tests before dispatch. Submissions were locked before comparison within each pair.

All 28 readings come from **one photograph of one stone** in family `STONE-G88`. These sessions share a model family. They are neither independent historical witnesses nor a human replication. The reader headers record possible familiarity. The original readings remain intact. The atlas removes packet identifiers, adds form IDs and sorts by form. The catalogue retains its original status as an inventory of text.

For visible continuity, both readers must record the mark without gaps, agree on segment count and connectivity, and have overlapping uncertainty disks at the corresponding endpoints. A recorded junction and a set containing both junction and crossing are compatible but unequal. If both readers leave both choices open, they share an uncertainty. A missing path requires visibility review. None of these is a pair of mutually exclusive decisions.

| Position | Pair | Segments | Matched landmarks | Max distance in pixels | Decision |
|---|---|---:|---:|---:|---|
| 01 | A/B | 9 / 7 | 8 | 4.47 | Damaged. A alone traces a side mark. B reports an interruption. |
| 01 | C/D | 8 / 6 | 6 | 8.60 | Both uncertain. C divides the faint arms. D traces the side mark. |
| 06 | C/D | 2 / 4 | 3 | 1.41 | Same tips and nearby elbow. D alone adds two shoulder vertices. |
| 07 | A/B | 4 / 5 | 5 | 1.41 | Shared central uncertainty. B splits the upper-right arm. |
| 07 | C/D | 5 / 4 | 5 | 1.00 | Shared central uncertainty. C splits the upper-right arm. |
| 09 | C/D | 3 / 3 | 6 | 1.00 | D reports two junctions. C retains both alternatives at both contacts. |
| 10 | C/D | 2 / 2 | 4 | 1.41 | Shared central uncertainty. C records an unknown continuation beyond the right tip. |
| 11 | A/B | 1 / 2 | 2 | 6.00 | B leaves the upper extent open and divides the stem. |
| 11 | C/D | 2 / 1 | 2 | 1.41 | Both locate the top together. C divides the stem and flags uncertainty. |
| 17 | E/F | 3 / 3 | 4 | 0.00 | Passes visible continuity. Cap breadth and the narrow right margin limit interpretation. |
| 20 | C/D | 10 / 8 | 12 | 2.24 | Both uncertain. A transverse trace obscures the left stem for C. D follows it through. |
| 22 | E/F | 4 / 4 | 4 | 1.00 | Both trace four joined sides. F flags uncertainty about nearby marks. |
| 23 | E/F | 15 / 14 | 14 | 3.16 | Both uncertain. The central contact is open and the outer bands curve. |
| 24 | E/F | 6 / 6 | 7 | 2.24 | Shared central uncertainty. Split locations differ and F flags uncertainty. |

The curator matched landmarks by visible location after lock, counting a shared end once per local feature. The [initial assignments](../../../../tools/runic/compare_machine.py) and the atlas specify each pair by segment ID and endpoint index. The reported uncertainty disks overlap on all **82 matched pairs**. This is a descriptive result for the selected correspondences. Unmatched features and reader-assigned radii prevent treating it as a measure of overall accuracy. The largest distance, between (99, 52) and (104, 45) on 01, is $\sqrt{74}$ pixels.

## Which alternatives remain?

- **01.** [Historical documentation](history.md) records surface impairment. The upper cap and its right end differ between C and D. C's three gaps do not match D's single unknown interval between the cap and possible short side mark. D's side mark resembles A's. B and C do not submit it as a separate run. Preserve all four alternatives.
- **06, 09 and 10.** D's extra shoulders on 06 are at (19, 26) and (19, 51). The upper-left cap of 09 is close to the border. On 10 the observed contact centers differ by one pixel vertically. D mentions a possible extension in prose. C records the open end explicitly. The graph retains those differences.
- **17 and 22.** For 17 the crop apex is (43, 22), the foot (25, 181) and the side tips (23, 49) and (63, 43). Both give the apex a four-pixel uncertainty radius. Their matching coordinates cannot locate individual attachments inside the broad patch. At 22, a pale notch and faint possible continuations below the corners deserve a second view.
- **20.** C's unknown interval from (24, 123) to (24, 127) has no counterpart in D. Both leave upper and lower gaps on the right. C splits the right stem at the side contact and allows both interpretations at three branch contacts. D specifies junctions there.
- **23 and 24.** On 23 the additional right-side vertex (110, 140) and the upper diagonal splits at (43, 56) and (34, 44) have no reliable pairing. On 24 the transition at (33, 96) versus (48, 118) is also left unmatched. These uncertain subdivisions of curved bands are retained for review. Interior intersections can be calculated more precisely than the image supports. No observed contact was snapped to a chord.

## Which proposed lines follow the pixels?

These exploratory checks address the three disagreements in the [first screen](machine.md). They reuse the [six brightness cutoffs](correction.md) on selected rows of the original crops. A line through two submitted endpoints predicts the horizontal coordinate at each integer row. Sample the nearest pixel, resolving exact half pixels to the even coordinate. Count a sample when its red, green and blue channels sum to **less than** three times the cutoff. A shared bend contributes one sample. A dark sample says nothing by itself about the cause of that color.

| Position and path | Inclusive rows | Samples | 50 | 60 | 70 | 80 | 90 | 100 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| 01 A · short side mark | 65–77 | 13 | 1 | 2 | 5 | 8 | 9 | 10 |
| 01 A · through arm | 68–71 | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| 01 B · gap probe | 68–71 | 4 | 0 | 0 | 1 | 1 | 2 | 2 |
| 07 A · upper right, one line | 34–115 | 82 | 66 | 72 | 75 | 77 | 79 | 79 |
| 07 B · upper right, two lines | 34–115 | 82 | 78 | 79 | 80 | 80 | 80 | 80 |
| 11 A · proposed upper extension | 30–35 | 6 | 0 | 0 | 0 | 3 | 4 | 4 |
| 11 A · single line | 36–175 | 140 | 140 | 140 | 140 | 140 | 140 | 140 |
| 11 B · two lines | 36–175 | 140 | 140 | 140 | 140 | 140 | 140 | 140 |

**01.** Sampling between the ends of B's gap does not insert a segment. The two interior sums are 333 and 350. The paths sample different columns, so also check the interval between them plus one pixel on each side. The minimum sums are 306 in columns 80–86 on row 69 and 350 in columns 79–84 on row 70. Even the widest cutoff finds no dark sample there. A's proposed side mark also misses rows 69–71 at every cutoff. Preserve the interruptions and the alternative traces. These small windows cannot establish absence outside their bounds.

**07.** B's split path has more dark samples than A's at all six cutoffs. The advantage falls from 12 rows to one. The extra vertex gives B more freedom to fit the image. C also splits the arm, but at (56, 60) instead of B's (61, 49). D keeps a single upper-right run. There is no unique bend location or resolved central connection.

**11.** The two paths select the same pixel on just 32 of 140 shared rows. Both remain dark throughout. C and D start at (14, 36), as B did. C places a split at (22, 130), one pixel from B's, while A and D use a single segment. Darkness alone cannot choose between them.

The [channel sums](probes.json) are samples from the [photograph by Gunnar Creutz](https://commons.wikimedia.org/wiki/File:Kylverstenens_futhark-inskrift_1384-1385.jpg), cropped without rescaling and summed as described above. Those samples are distributed under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/).

## How much can a reading shrink?

[Whole-form normalization](machine.md#does-size-change-the-information) preserves each relative endpoint exactly under a positive uniform change of size and a translation. This follows algebraically for any nonzero span. The script repeats the calculation with exact fractions for seven factors per reading. It retains the original endpoints, radii and contact choices. Scaling a set of coordinates cannot recover missing data or tell us whether two historical carvings used the same proportions.

A pixel grid introduces a second question. For a fixed reading let $d$ be the smallest separation between **distinct segment endpoint positions** using the larger of the two coordinate differences.

$$
d=\min_{p\ne r}\max(|p_x-r_x|, |p_y-r_y|).
$$

With scale $s>0$, place every point on the same grid by $Q(p)=\lfloor sp+U\rfloor$, component by component. The common offset $U$ ranges uniformly over the unit square. For two points with coordinate differences $a,b$, the fraction of the square that merges them is

$$
\max(0,1-s|a|)\max(0,1-s|b|).
$$

On one axis two shifted values land in the same unit interval over the fraction left after subtracting their separation, down to zero. The two axes vary independently. Thus **every offset preserves distinct positions exactly when** $sd\ge1$. Below that bound a closest pair merges over positive area. Above it, each pair differs by at least one pixel on some axis. This bound says nothing about angular error, stroke width or a contact inferred from an interior point.

For integer inputs and $s=1/q$, the only possible changes occur at multiples of $1/q$ on either axis. Enumerate the $q^2$ equal tiles using offsets $(i/q,j/q)$ for integers from 0 to $q-1$. Count a tile once if **any** pair merges. Adding pair fractions can double count the same tile. A separate calculation partitioned the axes only at the actual breakpoints and integrated the resulting rectangles.

| Scale | Readings with a merge for some offsets | Readings with a merge for every offset |
|---|---:|---:|
| 1/4 | 1 | 0 |
| 1/8 | 8 | 0 |
| 1/16 | 12 | 1 |
| 1/32 | 16 | 7 |

**The smallest nominal separation is three pixels.** At 01, reader C stops at (86, 68) and resumes at (89, 65). These two sides of a gap merge at quarter size for 1/16 of grid offsets. The exact common guarantee for the 28 supplied endpoint sets is therefore a scale of at least 1/3. At one-eighth size the original [ties-to-even calculation](machine.md) kept all positions distinct for A01 and B01. Under the offset experiment the fractions with a merge are 3/32 and 5/16 respectively. These tests use different rounding rules. Neither measures the probability of losing a real carving.

**Position 17 gives a useful contrast.** Its nominal minimum is 21 pixels, and both readings preserve distinct endpoints at every tested offset down to 1/16. At 1/32, both have a collision fraction of 3/16. If the reported radii bound endpoint errors, subtract both radii from each pair's separation, take the minimum and clip at zero. The triangle inequality makes this conservative. Using the largest radius at a repeated position gives lower bounds of 14 pixels for E17 and 13 for F17. A scale of 1/13 or larger therefore suffices for both under that assumption. Five other readings yield a zero lower bound. Their nominal result offers no such guarantee under this uncertainty calculation. These radii have no independent calibration.

## Replay and next decision

Run from the repository root with Python 3.12. The public commands use the recorded data. The tests also check every diagram line and compare both grid calculations for 112 reading–scale combinations.

```sh
python3.12 -m tools.runic.compare_machine
python3.12 -m tools.runic.reconcile
python3.12 -m tools.runic.reconcile --full-frame
python3.12 -m pytest -q tests/runic/test_arg01.py
```

The sole edit adds the crop origin to each coordinate to recover its position in the registered 2076 × 364 image. The export logs input and output IDs, offsets, inverse offsets and maximum error. Its record retains crop-relative reader notes verbatim. All 143 segments and 12 unknown intervals return exactly. Only two fractional contact coordinates in F23 and F24 incur roundoff, at most $7.82\times10^{-14}$ pixel. Integer contacts must return exactly. Derived contacts are checked within one floating-point step at the crop boundary, capped at half the declared increment. The original coordinates remain in the atlas.

For a private replay with Pillow, add `--packet /path/to/extracted-directory` to the reconciliation command. It checks the source JPEG, registered RGB raster, crop pixels, channel samples, packet orders and locked C–F submissions against the public export. The [original replay](machine.md#replay) verifies A and B separately.

**Follow-up.** The [Grumpan comparison](comparison.md) documents conflicting accounts of continuity. No matched contact yet satisfies the pilot. Seek a source with a documented disagreement about the connectivity of one identifiable contact. Register its provenance, use and crop before blind reading. Keep the competing descriptions out of the packets. If the new readers agree or both defer, record that result. Until a genuine dispute has been reviewed, retain this development atlas and defer primary selection and ASH feature assignments.
