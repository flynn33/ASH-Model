# Kylver G 88 · Measurements from two historical sources

[Study](README.md) · [Measurements](history.json) · [Replay](verify_history.py) · [Machine readings](machine.md)

**ARG-01 · 1 January 2027 · Development family STONE-G88**

How much of the same geometry can we recover from different depictions of the same object? I sampled three positions in an earlier drawing and a separate museum photograph. Both the sample windows and the threshold choices followed visual inspection. These exploratory measurements use the original image axes. The two sources have different framing and unknown relative perspective. They cannot establish incision dimensions or count as two independent artifacts.

## Results

The table gives the middle setting in degrees, the range over usable settings and the number usable out of 27. Positive tilt runs to the right as y increases. The separation at position 07 uses both diagonals and is unchanged by a common rotation.

| Quantity | Drawing | Museum photograph |
|---|---|---|
| 01 · main band tilt | 11.53 [10.97, 12.09] · 27 | −0.90 [−2.68, 0.00] · 18 |
| 07 · acute angle | 32.39 [31.86, 33.15] · 27 | 36.25 [33.14, 37.82] · 17 |
| 11 · main band tilt | 5.25 [4.48, 5.47] · 27 | −9.93 [−11.31, −8.53] · 18 |
| 01 tilt minus 11 tilt | 6.29 [5.73, 7.15] · 27 | 9.03 [8.05, 10.44] · 15 |

The nominal angle at 07 differs by 3.86°. Its two sensitivity ranges overlap slightly. The ranges for the relative tilt of 01 and 11 are disjoint. A change of uniform scale alone preserves both quantities exactly. These measurements also depend on which portions were sampled, projection, the illustrator's choices and the visibility of the bands. The ranges describe settings, with no statistical coverage guarantee. No gap, side branch, original stroke end or physical junction is inferred.

## Sources and procedure

- The [drawing record](https://commons.wikimedia.org/wiki/File:Kylverstenen_futhark.jpg) credits the printed source to Sigurd Agrell, *Lapptrummor och runmagi* (1934). Artist unknown. The [JPEG](https://upload.wikimedia.org/wikipedia/commons/8/85/Kylverstenen_futhark.jpg) is a later digital reproduction. Treat the dotted material on 01 as editorial evidence only.
- [Historiska museet, Kylverstenen, SHM 13436](https://samlingar.shm.se/object/B41A7D55-F30E-4706-92AD-CFD16596ADA6), [media 4 of 5](https://media.samlingar.shm.se/item/6BAA4DF4-5FCE-4730-A7B3-B1A29935E5F0), Christer Åhlin, Historiska museet/SHM, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Derived numerical channel sums from the 768 × 510 JPEG rendition. The visible dark material may include infill. Physical scale unknown.
- Accessed 1 January 2027. The verifier pins the precise input JPEG digests, sizes and sample coordinates. An archive may serve another rendition. For a source check, use the matching bytes and Pillow 13.0.0. No resampling, orientation change or contrast adjustment was applied.

In each image eight windows of nine columns by three rows sample the bands at two interior heights. See SOURCES in the script for center coordinates in pixels from the top left, x right, y down. The window pairs follow 01, 07 from upper left, 07 from upper right and 11. Coordinates at integer positions denote pixel centers. The two possible diagonal continuations used here are measurement hypotheses. Chords between samples describe direction only. They do not assert continuous support in between.

1. Take pixels at or below a threshold. Use grayscale 64, 128 or 192 for the drawing and RGB sums 190, 235 or 280 for the museum image. Choose one upper and one lower row offset independently from −1, 0 and +1, shared across the image. This gives 27 settings. The nominal setting uses the middle threshold and zero offsets.
2. Require one dark interval strictly inside each sampled row. Exclude empty, clipped and multiple intervals. Use the midpoint of the outermost included pixel centers. Reject a comparison if a required interval is missing.
3. Compute tilt as atan2(Δx, Δy) in degrees. For 07 take the smaller of the absolute difference and its supplement. For 01 minus 11 use a signed difference within the same image. Compare over usable settings before rounding.

## Cross-check against the 2011 examination

The [RuneS table](runesdb.csv) records selected fields from [RuneS find 266](https://www.runesdb.de/en/find/266), sequence A I. Open each numbered sign via the query parameter in [sign 11458](https://www.runesdb.de/find/266/inscription?sign=11458). Match by row position and transliteration. Sign IDs skip 11469. RuneS counts elements under its own classification. A hook may count as one element even when it would require multiple straight segments.

| Position | Sign | Surface impairment | Elements | Intersections |
|---|---|---|---:|---:|
| 01 | [11458](https://www.runesdb.de/find/266/inscription?sign=11458) | Yes | 3 | 2 |
| 07 | [11464](https://www.runesdb.de/find/266/inscription?sign=11464) | No | 2 | 1 |
| 11 | [11468](https://www.runesdb.de/find/266/inscription?sign=11468) | No | 1 | 0 |

RuneS records surface impairment at 01, 08, 12, 15, 16 and 18. [Runor](identities.csv) marks readings 01, 08 and 12 as damaged. These fields address different questions. RuneS flags uncertain graph classification at 12 and 18. An intersection count cannot distinguish a crossing from a connected node. The blind packets contained none of these data.

## Reproduce

From the repository root, the first command uses only Python 3.12 and the committed tables. The second additionally verifies 432 pixel samples against the two JPEGs.

```sh
cd docs/ash-runic-geometry/studies/ARG-01
python3.12 -I -S verify_history.py
python3.12 verify_history.py --images /path/to/Kylverstenen_futhark.jpg /path/to/museum.jpg
```
