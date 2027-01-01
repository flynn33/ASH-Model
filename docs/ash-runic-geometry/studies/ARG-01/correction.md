# Corrected geometry · Kylver G88-A-11

[Catalogue](README.md) · [Correction protocol](transcription.md#corrected-geometry) · [Results](correction.json) · [Source register](readings.json)

**Development example · 2027-01-01 · G88-A-11-C01**

The straight segment below follows a continuous part of the dark band in the registered Kylver photograph. Its two endpoints are the centers of the first and last qualifying rows. They mark the limits of a calculation. The full extent of the historical stroke remains unresolved.

![Endpoint-preserving correction with five sampled intervals](correction.svg)

## Reproduce the calculation

From the root of the `ash-runic-geometry` checkout, run the following with Python 3.12. The calculation uses only the standard library. It runs offline.

```sh
python3 tools/runic/arg01.py --correction
```

The [Python script](../../../../tools/runic/arg01.py) reads [9,632 channel sums](G88-A-11-rgb-sums.csv), computes the six results and compares them with [correction.json](correction.json). It prints the recomputed array as JSON on success. A changed input digest, different endpoints or inconsistent result produces a nonzero exit. The separate [finite baseline](../../verify_baseline.py) checks the ASH algebra.

A [second implementation](verify_correction.py) searches binary rows for runs of dark pixels and computes exact fractional offsets. It imports no project code. To check the results outside the repository, place just `verify_correction.py`, `G88-A-11-rgb-sums.csv` and `correction.json` together and run the script. From the branch root the command is

```sh
python3 docs/ash-runic-geometry/studies/ARG-01/verify_correction.py
```

The maximum offset for threshold 60 should be 317/164 px. Agreement checks the arithmetic. Both methods share the photograph and selection rule, so neither supplies an independent historical reading.

To write your own implementation, start with the CSV and the four rules below. The CSV has no header. Its 224 rows run top to bottom and its 43 columns run left to right, both indexed from zero. Each integer is the sum of the three 8-bit channel values of one pixel, from 0 through 765. The test uses only that sum, so no color conversion, online download or reader key is needed. Compare the maximum offsets rounded to six decimal places with the JSON. The table displays three decimal places.

## What changed

At threshold 60 the selected interval runs from row 37 through 119 inclusive. Joining the two midpoints gives the following line in crop pixels, with x increasing to the right and y increasing downward.

$$
P(t)=(14.5,37)+t(4.5,82),\qquad 0\le t\le1.
$$

The straight segment keeps a horizontal displacement of 4.5 pixels. Forcing it vertical would move an endpoint. The crop offset is (765, 64), so the full-image coordinates are (779.5, 101) and (784, 183). Subtract the offset to recover the crop coordinates.

For example, row 90 has dark pixels from x = 15 through 20. Their midpoint is 17.5. The corrected line passes through x ≈ 17.409 there. The original midpoint remains in the record. The line alone cannot recover it.

## Sensitivity to the band selection

This exploratory calculation uses the unscaled RGB crop `p11.png` in the curator package. The six thresholds and the three-pixel minimum are development choices. The illustration uses 60 for clarity. No threshold was preregistered or selected for subsequent rune classification.

1. On each row, find consecutive pixels with R + G + B strictly below three times the threshold. Retain intervals at least three pixels wide.
2. A row qualifies when it has exactly one such interval. Break the block at any missing or competing interval. Start a new block if consecutive intervals share no column.
3. Take the longest consecutive block, using the earliest in a tie. Require at least two rows. Join the first and last interval midpoints. This procedure is specific to this upright and cannot resolve branches or contacts.
4. At each row compare the line's x coordinate with the interval midpoint. Report the largest absolute horizontal difference. Count a line position as outside if it falls beyond the outer pixel edges, half a pixel past the leftmost or rightmost center.

| Threshold | Rows | First midpoint | Last midpoint | Maximum offset (px) | Rows outside |
|---:|---:|---|---|---:|---:|
| 50 | 83 | (14, 38) | (21, 120) | 1.415 | 0 |
| 60 | 83 | (14.5, 37) | (19, 119) | 1.933 | 0 |
| 70 | 84 | (14.5, 37) | (19, 120) | 2.030 | 0 |
| 80 | 61 | (16, 59) | (19, 119) | 1.900 | 0 |
| 90 | 56 | (15.5, 59) | (21, 114) | 1.500 | 0 |
| 100 | 22 | (15, 35) | (16, 56) | 1.690 | 0 |

All six lines stayed within their own selected intervals at the sampled row centers. The selected portions differed substantially. At threshold 100 the selected block ends at row 56. At threshold 90 it starts at row 59. These are repeated measurements of one photograph, and the offsets describe different portions of it. They cannot determine a preferred angle or demonstrate that the entire original stroke was straight.

## Audit and reversal

The [registered crop](readings.json) and its SHA-256 digest identify the unchanged input. The [result record](correction.json) keeps the six summaries, five illustrative row intervals and the crop translation. Restore the original evidence by returning to the verified crop. Recompute the intervals from that crop whenever the correction is reviewed. Nothing is painted over, and no missing segment is filled.

For the additional source check, use the repository test environment with Pillow and supply the extracted curator directory. This compares every published channel sum to the registered crop. The test module can run separately without that directory.

```sh
python3.12 tools/runic/arg01.py --check-digests --verify-pilot /path/to/curator
python3.12 -m pytest -q tests/runic/test_arg01.py
```

The [photograph by Gunnar Creutz](https://commons.wikimedia.org/wiki/File:Kylverstenens_futhark-inskrift_1384-1385.jpg) is available under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). The [numeric crop data](G88-A-11-rgb-sums.csv) derive from that photograph by unscaled cropping and summing color channels. They are distributed under the same [CC BY-SA 3.0 license](https://creativecommons.org/licenses/by-sa/3.0/). The plot shows calculated coordinates. Keep this example outside the reader packets. Record any prior exposure. The [independent readings](reconciliation.md) leave the bend at position 11 unresolved. No ASH state is assigned.
