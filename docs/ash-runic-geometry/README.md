# ASH Runic Geometry

**Research plan v0.1.0 · 30 December 2026 · James Daley**

Can a single, reproducible description of rune strokes place related forms of the Elder Futhark in the same ASH orbit more often than comparable encodings would by chance?

The project has two goals. First, test how much structure a fixed geometric encoding preserves across 24 rune identities and their documented variants. Second, use the same algebra to construct new bindrunes and branching designs whose transformations can be traced back to their inputs. A negative result in the first study still leaves a usable design system.

[Mathematical basis](MATHEMATICS.md) · [Research roadmap](ROADMAP.md) · [Reference values](baseline.json) · [Verification script](verify_baseline.py)

[Browse the 21 phase plans](plans/README.md) · [Next research phases](ROADMAP.md#next-research-phases) · [Original Master Plan archive](plans/ASH-Runic-Geometry-Master-Plans.zip)

Roadmap v0.4.0 includes six follow-ups. The [angle study](studies/ARG-20/README.md) tests straight intersections and the order of their angles in corrected geometry. The [junction-order comparison](studies/ARG-15/README.md) and [connected-path controls](studies/ARG-18/equivalence.md) are complete. The [historical search](studies/ARG-01/contact-followup.md) continues. The archive preserves roadmap v0.2.0, its 15 plans and JSON ledgers, the ARG-00 replay audit and the original start requests.

[Current evidence and outstanding tests](studies/progress.md) · [Constructed examples and independent replay](studies/controls/README.md)

## From a historical mark to an ASH state

| Representation | What we record |
|---|---|
| Historical geometry | The source image, visible marks, measured endpoints, uncertainty and areas where the evidence is incomplete. |
| Corrected geometry | Straight segments between supported endpoints, with each correction linked to its original observations. Preserve bends, gaps and alternative readings of contacts. |
| ASH geometry | The encoding of a reviewed form under the fixed feature map. Assignment awaits the atlas and encoding studies. |

The [Kylver example](studies/ARG-01/correction.md) demonstrates how to straighten a visible band while retaining its tilt. Correction is a modeling operation. The intended historical construction remains an open question.

The [blind machine readings](studies/ARG-01/machine.md) compare three Kylver marks and test uniform resizing. The [follow-up](studies/ARG-01/reconciliation.md) checks the source pixels and measures the effect of pixel grid alignment on all 28 readings. The [historical comparison](studies/ARG-01/history.md) measures a drawing and a separate museum photograph.

[Scale a corrected rune](studies/ARG-01/scaling.md) directly from its endpoints. The worked Tiwaz example shows which measurements stay fixed. The six partial-stroke corrections show how changing an endpoint can change a proportion.

The [fixed-scale sensitivity study](studies/ARG-01/sensitivity.md) shows which measurements survive endpoint and contact uncertainty. It includes the exact distances that reverse two Tiwaz measurements and compares 26 pairs of machine readings.

The [orientation study](studies/ARG-01/invariance.md) finds that 11 of 52 readings can give opposite definite answers about slant under rotation. It derives two ratios that survive turning, mirroring, resizing and subdividing the same straight lines. Both change under an allowed movement of the Kylver 17 junction.

The [endpoint study](studies/ARG-01/bounds.md) finds a common pair of scores in 12 of 26 reader pairs. All four readings of Kylver 07 can reach the same geometry. The comparison between objects remains limited by missing or uncertain segments.

The [Kylver position study](studies/ARG-01/positions.md) separates 25 of 28 pairs across eight positions. Three pairs can share both scores exactly within the reported endpoint limits, so the scores alone cannot uniquely identify the forms.

Adding the [length ratio](studies/ARG-01/length.md) separates all 28 pairs within the recorded disks. The [angular controls](studies/ARG-01/source-review.md) show that different shapes can still share all three measurements. The [historical pilot](studies/ARG-01/junction-review.md) remains open.

### Check the mathematics

From the research branch root, run these standard-library checks with Python 3.12.

```sh
python3 tools/runic/arg01.py --correction
python3 docs/ash-runic-geometry/studies/ARG-01/verify_correction.py
python3 docs/ash-runic-geometry/verify_baseline.py
python3 -m tools.runic.score_bounds --check
python3 -m tools.runic.positions --check
```

The first command [recomputes the Kylver example](studies/ARG-01/correction.md#reproduce-the-calculation) from the published numeric input. The second checks the same data with exact fractions. The third verifies the finite ASH reference. The fourth checks the endpoint bounds and all 82 comparisons. Rune classification remains open.

## What the first experiment teaches us

Consider the proposed transcription of ᛟ as `000110110` and ᛗ as `101100100`. Both have weight four. They differ in four positions. Yet they lie in different orbits because one of the changed positions is coordinate 8, which every ASH translation preserves.

Changing which stroke receives coordinate 8 can change the answer. This makes the choice of encoding part of the experiment. The two strings above are regression examples only. No approved glyph atlas exists yet.

## Research objectives

1. **Define the observations.** Catalogue sourced forms, distinguish inscription variants from modern redrawings and record every decision to join, split or orient a stroke.
2. **Test representation quality.** Measure coverage, collisions and reconstruction loss before examining orbits. A feature vector may summarize a drawing without identifying it uniquely.
3. **Classify the accepted states.** Publish the representative, syndrome, admissible translations and decoding distances for each state. Retain ambiguous and unrepresentable cases in the inventory.
4. **Test the geometry.** Compare the fixed mapping against all relabelings of the seven mutable features and against matched angular symbols. Report the size and uncertainty of any effect, including null results.
5. **Construct and evaluate.** Compare overlay with cancellation, record the action at each branch and test what can be recovered after controlled damage.

## Scope and evidence

| Evidence | What it supports |
|---|---|
| Finite enumeration | The canonical code contains seven Fano lines and their seven complements among its weight-four masks. |
| Registered glyph experiment | Whether a specified mapping captures structure in the selected corpus. This remains open. |
| Constructed artwork | A reproducible modern design and its transformation history. |
| Historical interpretation | Requires independent runological evidence. A geometric match alone cannot establish original intent or shared meaning. |

The project reuses the [ASH algebra](../canonical-computational-specification.md). The proposed stroke features belong to a separate application of that algebra. The original image measurements, state ordering, code and decoder stay fixed.

## Reproduce the baseline

From the repository root with Python 3.10 or later, run

```sh
python3 docs/ash-runic-geometry/verify_baseline.py
```

The read-only check uses the standard library. It reconstructs the code from the four rows, compares every message and state with both reference tables, checks all 21 pairs of Fano points, enumerates all 5,040 relabelings and runs a positive and a negative orbit control. It exits unsuccessfully on a discrepancy. The check covers the finite research baseline only.

**Next decision** — Can eight independently defined binary features represent the selected forms at an acceptable loss? Start with [ARG-01](ROADMAP.md#arg-01--source-atlas). Document the corpus and geometry before giving any feature a mathematical role.
