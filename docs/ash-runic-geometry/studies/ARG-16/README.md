# ARG-16 · Which earlier comparisons match by identity?

**2 January 2027 · Stage 1 only · Development evidence**

[Study plan](../../plans/ARG-16.md) · [Identity audit](identity-audit.csv) · [Python replay](../../../../tools/runic/arg16.py) · [Tests](../../../../tests/runic/test_arg16.py)

**24 of the 32 comparisons concern the same catalogue identity.** The remaining eight compare Kylver **o** with Grumpan **d** at position 24. Reusing a row number there would mislabel two distinct forms as a replication.

| Position | Kylver and Grumpan | Reader combinations | Separated | Unresolved | With a reported gap |
|---|---|---:|---:|---:|---:|
| 07 | EF-G and EF-G | 16 | 4 | 12 | 16 |
| 17 | EF-T and EF-T | 8 | 6 | 2 | 6 |
| Same identity | Two identities | 24 | 10 | 14 | 22 |
| 24 | EF-O and EF-D | 8 | 0 | 8 | 8 |

The last column overlaps the outcome columns. Among the ten same-identity separations, eight include a gap. The other two both reuse the same uncertain Grumpan reading, H at 17, against Kylver readers E and F. Every Grumpan submission in the table carries an uncertainty flag. Missing segments can change the measurements.

## What was checked

The [original experiment](../ARG-01/bounds.md) compared direction spread and hull ratio. A separation rules out a simultaneous match for those submitted segments within their endpoint limits. An unresolved comparison leaves equality open. No new measurements, length ratios or identity predictions enter this audit.

The [input revision](https://github.com/flynn33/ASH-Model/commit/8c897050c237339c73e3c54a46b340c66674cee2) fixes the three cross-object groups in [bounds.json](../ARG-01/bounds.json). The replay checks the original digest, validates [source records](../ARG-01/sources.csv) and [family assignments](../ARG-01/splits.csv), then joins each reading's full form ID to the [catalogue](../ARG-01/identities.csv). The CSV preserves the individual decisions on both scores and their joint decision. Printed drawings and repeat views of the same object stay outside these groups.

The 32 rows reuse eight Kylver and twelve Grumpan machine readings from just two development families, STONE-G88 and DIE-260. The rows cannot yield 32 independent observations. Neither family supplies an unseen test. The reserved DIE-377 forms share a die and their geometry remains sealed.

## Remaining work

Stage 2 needs an approved [ARG-01 atlas](../../plans/ARG-01.md) and independently allocated families. The test of identification across inscriptions remains open. Its references, matching groups, coverage, effect criterion and handling of uncertainty must be registered before opening targets. Keep the original ARG-04 replication allocation first.

## Replay

Run from the repository root with Python 3.12 and the pinned test dependencies. The first command rebuilds the upstream numerical comparisons from the archived readings. The second checks the exact CSV bytes. Omit `--check` from the second command to print the table.

~~~sh
python3.12 -m tools.runic.score_bounds --check
python3.12 -m tools.runic.arg16 --check
python3.12 -m pytest tests/runic/test_arg16.py tests/runic/test_source_review.py
~~~
