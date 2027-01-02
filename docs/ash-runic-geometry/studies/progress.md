# Runic geometry research status

**2 January 2027 · [Roadmap](../ROADMAP.md) · [Phase plans](../plans/README.md) · [Constructed controls](controls/README.md)**

The three measurements separate **all 28 pairs of eight Kylver positions** within the declared endpoint disks. The result uses 15 corrected readings from one stone. Its scope ends there. The primary ASH question requires approved source geometry, a frozen encoding and independent tests.

## What changed

1. The [length study](ARG-01/length.md) adds total corrected length divided by endpoint diameter. It resolves the three exact two-score collisions while preserving a common attainable triple at all five repeated positions. All 95 comparisons across positions are separated. Both the choice of measurement and the separating inequalities followed inspection of these data.
2. The [negative controls](ARG-01/source-review.md) demonstrate that the same three scores can miss a change in connectivity or proportions. Infinitely many distinct shapes can share a triple.
3. The [junction review](ARG-01/junction-review.md) checked 52 readings and 135 decisions. None selects a crossing alone. It also records the identifiable points and remaining uncertainties in published accounts. No pair of mutually exclusive decisions has been established at a single physical contact.
4. The [rehearsal](controls/README.md) runs the subsequent methods on constructed examples. It includes a dated protocol, a separate prediction commit, answer verification, explicit failures, an independent machine replay and ten reproducible outputs. These controls supply no historical outcomes.

## Status by study

The status column tracks the original study. A control test never satisfies an empirical prerequisite. Rows for the later studies describe work that can be checked now and the evidence needed to proceed.

| Study | Status | Available evidence | Remaining requirement |
|---|---|---|---|
| [00 · Finite reference](../plans/ARG-00.md) | Complete | [512 states, translations and incidence](../baseline.json) | Recheck at every release |
| [01 · Atlas](../plans/ARG-01.md) | Active | [Recorded and excluded cases](ARG-01/source-review.md), [three measurements](ARG-01/length.md) | Resolve the pilot, review both readings, allocate primaries, controls and independent samples |
| [02 · Measurement](../plans/ARG-02.md) | Open | [Lossless constructed grid](controls/protocol.md) | A geometry-only historical map, blind quality test and dated freeze before orbit access |
| [03 · State inventory](../plans/ARG-03.md) | Open | [276 historical exclusions](ARG-01/pair-exclusions.csv), [276 constructed comparisons](controls/pairs.csv) | Approved primary forms and the registered map |
| [04 · Exact comparison](../plans/ARG-04.md) | Open | [All 5,040 control permutations](controls/permutation-counts.json) | A primary denominator, matched alphabet and unused replication family |
| [05 · Construction](../plans/ARG-05.md) | Open | [Overlays](controls/overlays.csv), [branch histories](controls/paths.csv), [damage trials](controls/damage.csv) | Real source segments and their frozen feature traces |
| [06 · Release](../plans/ARG-06.md) | Open | [Control report](controls/README.md) and [manifest](controls/manifest.json) | Both original studies 04 and 05 and their independent review |
| [07 · Projection](../plans/ARG-07.md) | Open | [Shared matrices and reconstructed stars](controls/fits.json) | Independent target graphs and a registered edge search |
| [08 · Ætt groups](../plans/ARG-08.md) | Open | [Recorded sequence evidence](ARG-01/sequences.csv) and [exact conditional comparison](finite-controls.md) | Complete or explicitly partial historical groups joined to approved states |
| [09 · Incidence](../plans/ARG-09.md) | Open | [Committed events](controls/events.json) and [line counts](controls/incidence.json) | Independent historical junctions with a locked segment-to-feature rule |
| [10 · Operators](../plans/ARG-10.md) | Open | [Inverse, composition and transfer checks](finite-controls.md) | Independent relation applications, withheld targets and nearest-shape control |
| [11 · Semantic relations](../plans/ARG-11.md) | Open | [Four later textual entries](ARG-01/relations.csv), separate [invented labels](finite-controls.md) | Independent blind labels, comparable traditions and disjoint held-out pairs |
| [12 · Dimension](../plans/ARG-12.md) | Open | [8D, 9D, 10D and planar fits](controls/fits.json) | Matched held-out objects with common tuning and complexity rules |
| [13 · Adinkra](../plans/ARG-13.md) | Open | [Embeddings and obstructions](controls/embeddings.json) | Sourced connectivity, defensible colors and matched controls |
| [14 · Prediction](../plans/ARG-14.md) | Open | [Sealed predictions](controls/forecasts.json) and [released keys](controls/answers.json) | Frozen historical model, independent custody and unseen targets |

## Follow-up questions

[Roadmap v0.3.0](../ROADMAP.md#next-research-phases) adds five open studies. Each row separates the observation that motivated the question from the test still to run.

| Study | Existing evidence | Next test |
|---|---|---|
| [15 · Junction order](../plans/ARG-15.md) | [Distinct drawings share all three scores](ARG-01/source-review.md) | Test ordered positions against single and double crossbars, then check repeated readings. |
| [16 · Identification](../plans/ARG-16.md) | [Positions 07 and 17 share identities across rows, position 24 differs](ARG-01/identities.csv) | Freeze identity matches and compare new forms with matched alternatives. |
| [17 · Bit stability](../plans/ARG-17.md) | [Uncertain endpoints and graph choices](ARG-01/sensitivity.md) | Bound the possible states under the frozen map before consulting the orbits. |
| [18 · Connected paths](../plans/ARG-18.md) | [All 26 origin-edge fits match the planar model](controls/README.md) | Compare binary vertex constraints with unrestricted planar steps. |
| [19 · Predictive value](../plans/ARG-19.md) | [Both synthetic predictors recovered 16 of 32 strokes](controls/README.md) | Compare one predictor with and without a single ASH rule on new hidden targets. |

## What permits the next historical step?

The next source target is the lower branch on Stetten STE 133/21 described in the [junction review](ARG-01/junction-review.md). Identify the exact pair of traces and seek independent documentation of their contact. The proposed carving order alone leaves connectivity open. Verify the registration and obtain two blind machine readings under the [pilot rules](ARG-01/transcription.md). Require one crossing-only and one junction-only decision at that same contact. Retain agreements, exclusions and open alternatives. A new observation must remain separate from the controls and the two development families. Keep the reserved DIE-377 geometry sealed.

Until the case review succeeds, no primary selection or feature optimization on the historical sample is authorized by this protocol. A future historical registration must use separate evidence, specify the primary statistic and matched comparisons, predeclare multiplicity and missingness handling, and precede the corresponding outcomes. A null or inconclusive result under that design is publishable.

## Verification

Use Python 3.12 at the repository root with the [pinned test dependencies](../../../requirements-test.txt). The controls and source checks are offline. External historical interpretations can be examined through the edition links. The [case data and derivations](ARG-01/length.md) and [control report](controls/README.md) specify their respective procedures and limitations.

~~~sh
python3.12 docs/ash-runic-geometry/verify_baseline.py
python3.12 -m tools.runic.junction_review --check
python3.12 -m tools.runic.source_review
python3.12 -m tools.runic.positions --check
python3.12 -m tools.runic.length --check
python3.12 -m tools.runic.angular_controls
python3.12 -m tools.runic.arg06 --check
python3.12 -m pytest
~~~
