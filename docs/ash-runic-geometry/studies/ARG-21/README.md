# ARG-21 · What a common direction adds

[Protocol](protocol.md) · [All pair decisions](pair-decisions.csv) · [Linked directions](linked-turns.json) · [Contact and source map](contacts.csv)

![The two crossbars differ only in one tilt](examples.svg)

Both drawings have two smaller angles of approximately 53.13°. Only the left drawing has parallel staves. A simultaneous reflection changes both tilts together. Changing one tilt can change the angle between the outer lines even when every piece keeps its length.

| Comparison of 25 constructed drawings | Ties among 300 pairs | False ties |
|---|---:|---:|
| Relative lengths alone | 52 | 24 |
| Separate smaller openings | 52 | 24 |
| Linked lines | 28 | 0 |
| All linked rays in one frame | 28 | 0 |
| Proportional squared distances | 28 | Reference |

The common frame resolves **24** local ties. Zero equivalent pairs separated. An independent enumeration interchanges the staves and mirrors both tilts together. These generate all possibilities because the connector is unique. The lengths agree exactly when the unordered pair of absolute tilt classes agrees in this family. Perpendicular staves carry no tilt sign.

### Fixed positions

Only 09, 22 and 24 have links, with one, four and four respectively. Among 28 position pairs, 25 lack a link on at least one side in all completed cases. The other 3 have different topology. No local tie can be tested between whole positions. Seven incomplete assignments stay unresolved. Keep the last link of 24 as a geometric observation even when switching is forbidden. The [imposed equalities](imposed.json) are controls only.

### Replay

Run `python3.12 -m tools.runic.geometry.arg21 --check` at repository root or use `--rebuild NEW_DIRECTORY`. These are machine checks. Entries in the linked table index runs from zero. The contact map numbers source runs from one, in the same order. A null list means unknown and an empty list means no link. The assignment rows retain every alternative. Only the position rows count toward the denominator.

Translation cancels in differences. Positive uniform scaling multiplies dot product and determinant by the same positive square. Rotation preserves both. Reflection flips every determinant together. Reversing the connector changes both signs before squaring. Subdivision adds only a removable straight vertex. Every constructed and completed drawing passes these tests, including the nine fixed scale factors. Direct and composed turns agree for all observations.
