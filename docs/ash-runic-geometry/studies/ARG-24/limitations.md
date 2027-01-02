# ARG-24 · Does ASH preserve shared turns?

[Protocol](protocol.md) · [Feature audit](feature-map.json) · [Assignment words](states.csv) · [Position pairs](orbit-pairs.csv) · [All coordinate orders](relabelings.csv) · [Controls](checks.json)

**No informative contrast.** The [recurrence test](../ARG-22/README.md) supplied zero positives. Of 28 pairs, 22 have a confirmed empty member, five are unresolved and only 22–24 qualifies as a negative. Its closure bits differ. No group has both positive and negative cases with the same closure and three or four changed mutable coordinates. The effect, rank and upper-tail fraction are undefined.

### Before orbit scoring

The original predicate order assigns six distinct states to six fully resolved positions. The seven incomplete assignments at 07 and 09 prevent unique states there. Over the six resolved positions, predicates 3, 4 and 7 never fire. A complete version of 07 would share the all-zero word with 11. That conditional coincidence is excluded. The method maps both choices at 24 to the same word even though two additional paths become legal when the crossing is joined.

| Position | Nine-bit state |
|---|---|
| 06 | `100000001` |
| 10 | `000001001` |
| 11 | `000000000` |
| 17 | `000010001` |
| 22 | `110000011` |
| 24 | `110001001` |

These words survive the [shape witnesses](../ARG-23/README.md) and all registered transformations. Incidence, dot signs, line parallelism, the presence of a reflex gap and closure are invariant under similarities after subdivision removal. A reflection reverses cyclic order and preserves the gap sizes.

### Arithmetic controls

The specified order yields 1 nonzero translation among 15 resolved pairs, linking 17 to 24. Position 17 has no eligible two-turn path. This descriptive count includes pairs without usable paths. It cannot test the proposed relationship. All 5,040 global orders give 30 distinct line sets with 168 orders each. The blank statistic column records the missing contrast. Each comparison agrees under minimum representatives, XOR membership and syndrome equality.

The separate star occupancy map covers 256 states in 16 admissible orbits. Only the identity preserves the code among the eight square frames. Position in the frame matters for this diagnostic map. The two worked controls reproduce the expected negative and positive outcomes. No projection is used and no dimensional preference follows.

Replay with `python3.12 -m tools.runic.geometry.arg24 --check` from repository root with the source package installed or `PYTHONPATH=src`. Use `--rebuild NEW_DIRECTORY` to regenerate. The prediction comparison remains exploratory.
