# ASH Runic Geometry roadmap

**2 January 2027 · Version 0.5.0 · Corrected geometry**

[Phase plans](plans/README.md) · [Fixed inputs](plans/geometry-inputs.json) · [Results to date](studies/progress.md) · [ASH mathematics](MATHEMATICS.md) · [Repository tracker](../../ROADMAP.md)

**Which relationships between intersection angles survive changes of size and orientation, recur across drawings, and help predict a missing direction?** Use the corrected straight segments already published. The research objects are the drawings themselves. The final comparison asks what the ASH Model adds to an ordinary geometric calculation.

## Next research phases

Start with **[ARG-21 · Angles on a shared line](plans/ARG-21.md)**. At position 09 a single crossbar meets two staves. Measuring the smaller angle at each end discards which way each stave leans. The example below fixes the two smaller angles, every relative segment length and the graph. Only the arrangement changes.

![Two constructed crossbars with equal local angles but different relative stave directions](plans/linked-angles.svg)

Can the measurement separate A and B while recognizing a rotated, reflected or uniformly scaled copy of either? Test that first. Then apply the same rule to the fixed drawings, starting with 09. The illustration is a constructed check, separate from the results.

| Phase | Question | Required result | Depends on |
|---|---|---|---|
| [ARG-21](plans/ARG-21.md) | What do contacts on one line tell us together? | Exact relative turns, side assignments and compatible paths | Published ARG-15 and ARG-20 geometry |
| [ARG-22](plans/ARG-22.md) | Which ordered turns recur within and across drawings? | Complete recurrence table with geometric identities marked separately | 21 |
| [ARG-23](plans/ARG-23.md) | How much of the drawing do angles determine? | Reconstructed directions and explicit examples of any freedom left | 21, in parallel with 22 |
| [ARG-24](plans/ARG-24.md) | Does ASH preserve the angular relationships found independently? | Fixed map, coverage, collisions and exact comparison with other labelings, or a demonstrated limitation | 22 and 23 |
| [ARG-25](plans/ARG-25.md) | Can a hidden direction be recovered? | Paired predictions, ambiguity, failures and reproducible release | 22 and 23 for geometry, 24 for the ASH comparison |

All five phases are planned. ARG-21 is ready. A negative result closes a question when the evidence and checks are complete. The geometric prediction test proceeds even if no usable ASH map emerges.

## Decisions that apply throughout

- **Keep the geometry fixed.** Use the [eight published positions](plans/geometry-inputs.json), with the existing contact alternatives. A straight run has its recorded endpoints. Do not snap angles, move points to improve a match or complete a gap. Keep the earlier constructed X and shared-angle examples in a separate comparison. Equality imposed when making an example cannot count as independent recurrence.
- **Preserve the whole drawing.** Translate, rotate, uniformly resize or reflect the entire drawing. Keep contact order and incidence. A crossing supplies geometric angles but permits no switch between strokes. Compare each supported graph and report any dependence on that choice.
- **Put angles first.** Use ordered sectors, signed turns and relative directions. Measure any length only as a dimensionless ratio, in a separate comparison. Use exact arithmetic for decisions. Round degrees only in figures and tables.
- **Count drawings once.** Multiple readings, reversals, graph alternatives and resized copies add no new positions. Report the coverage of each test, including positions with no eligible contact. Report constructed families separately.
- **Test a geometric rule before asking about ASH.** Define the angle relations without seeing orbit results. Compare to simpler explanations, publish collisions and retain uninformative outcomes. An ASH encoding must preserve the allowed symmetries.

## Where the evidence starts

The [junction study](studies/ARG-15/README.md) supplies the placements. The [angle study](studies/ARG-20/README.md) supplies 70 sectors in 26 contact records from 15 readings. Its controls distinguish angle order from an unordered list. Its crossbar examples also show that many different common angles can be constructed. No particular angle in that interval is a target for this work.

| Fixed geometry | Role in the new tests |
|---|---|
| 09 | Two contacts on a shared crossbar |
| 22 | Closed sequence of four bends |
| 24 | Open chain and a contact with two graph choices |
| 06, 07, 10, 11, 17 | Single bend, four arms, through lines, no contact and a three-ray junction |

The [phase index](plans/README.md) defines the evidence package, independent checks and stopping rules. The first action is to verify the input hashes and record the ARG-21 comparison rules before computing a new table.

## Prior studies

The 0.5.0 work replaces the previous queue. Source collection, design intent and semantic interpretation are outside its scope. There is no atlas, disputed-contact or reader prerequisite. No reserved material is needed.

### ARG-01 · Source atlas

The [existing record](studies/ARG-01/README.md) is retained with further work deferred. Its former requirements apply only to that earlier study.

## Additional studies

ARG-00, 15, 18 and 20 retain their completed scopes. The earlier versions of ARG-01–14, 16, 17 and 19 are deferred. Their published results and original criteria remain intact. Useful geometric questions from those plans now have separate tests above.

[Earlier roadmap v0.4.0](https://github.com/flynn33/ASH-Model/blob/2f8c8ca55fbab45fe2641cf0f1ffb5492c65f373/docs/ash-runic-geometry/ROADMAP.md) · [Plan archive](plans/README.md#sequence-and-dependencies) · [Prior results](studies/progress.md#follow-up-questions)
