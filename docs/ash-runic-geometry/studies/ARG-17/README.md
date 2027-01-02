# ARG-17 · Finite witness checks

**2 January 2027 · Constructed examples · [Historical study](../../plans/ARG-17.md) open**

The [audit](../../../../tools/runic/arg17.py) accepts a finite list of joint outcomes. Each witness ID records one eight-bit payload, a rejection with a reason or an unknown with a reason. The ninth bit follows parity. One ID must stand for one complete placement and contact choice. Individual bits from incompatible placements cannot be combined.

## A shared endpoint changes two answers

On a labelled line with fixed ends at −2 and 2, let the junction take exactly three positions. Compare the left length and right length separately with 2 using strict greater-than. The six unused slots are zero. These are toy predicates for testing the audit. No historical feature has been selected.

| Junction | Left length | Right length | Two answers | State with parity |
|---:|---:|---:|---|---|
| −1 | 1 | 3 | 01 | `010000001` |
| 0 | 2 | 2 | 00 | `000000000` |
| 1 | 3 | 1 | 10 | `100000001` |

Both answers vary. They cannot both be 1 because the lengths sum to 4. This rules out the apparent fourth payload. The results agree at factors 1/7, 1 and 13 when the endpoint range and threshold scale with the coordinates. The algebra also works at any positive scale.

## What the check certifies

A nonempty list declared exhaustive can establish stability or universal rejection within that finite list if all outcomes are resolved. Empty or incomplete domains and missing support retain an unresolved flag. Two distinct states prove variation. An acceptance and a rejection prove variation in acceptance. Both findings may coexist with remaining uncertainty.

The caller is responsible for proving admissibility and coverage. The software does not establish that any sampling of continuous endpoint disks is exhaustive. It cannot certify an empty feasible domain as stable. Any historical evaluation still requires a frozen ARG-02 map, a joint feasibility analysis and an independent review before orbit access.

## Replay

From the repository root with Python 3.12, run

~~~sh
python3.12 -m tools.runic.arg17 --check
python3.12 -m pytest tests/runic/test_arg17.py
~~~

The [tests](../../../../tests/runic/test_arg17.py) exercise all 256 parity extensions, the shared endpoint, incomplete lists, contradictory witness IDs, rejections and missing support. The examples establish software behavior only.
