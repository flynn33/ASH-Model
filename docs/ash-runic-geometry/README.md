# ASH Runic Geometry

**Corrected geometry · Results from ARG-21 through ARG-25 · 2 January 2027**

What information do angles carry when we follow them from one intersection to the next? We study the existing straight-segment drawings as mathematical objects. The goal is to determine which angular relationships recur, which parts of a drawing they determine and whether the ASH Model improves a prediction made from geometry alone.

[Current roadmap](ROADMAP.md#next-research-phases) · [Five investigation plans](plans/README.md) · [Fixed geometry inputs](plans/geometry-inputs.json) · [Findings](studies/progress.md) · [ASH mathematics](MATHEMATICS.md)

## [ASH Runic Register v1](register/v1/README.md)

Explore [all 25 inputs](register/v1/ASH-25-Fieldbook.pdf) or look up a result in the [illustrated register](register/v1/ASH-Runic-Register-v1.pdf). The [complete table](register/v1/occurrences.csv) preserves 800 ASH cases and 50 separate control calculations. The [169 open states](register/v1/open-states.csv) have no parallel in the selected sample. The comparison uses a full chart and a separate symbol, leaving the registered eight-position studies below intact.

## [Five completed studies](studies/findings.md)

With contact order and angles, every relative direction was recoverable in the 17 complete graph assignments. Proportions remained free at seven of eight positions. The ASH filter abstained throughout the separate prediction test. [Reproduce the calculations](studies/findings.md#reproduce-the-five-studies).

[ARG-21](plans/ARG-21.md) starts at the two ends of one crossbar. The constructed examples below have equal smaller openings, identical relative lengths and the same connections. Look at which side of the bar contains each acute sector.

![Two drawings with equal smaller angles and a different relationship between their staves](plans/linked-angles.svg)

The study compares independent angle lists with a measurement that uses the same direction along the bar at both ends. It then follows a closed sequence of bends and a path through an intersection. Lengths enter only as relative controls.

## What is already available

| Evidence | What it contributes |
|---|---|
| [Corrected placements and connections](studies/ARG-15/README.md) | Fixed coordinates and contact alternatives for eight positions |
| [Intersection angles](studies/ARG-20/README.md) | Exact cyclic sectors, constructed comparisons and examples of several attainable openings |
| [Scale](studies/ARG-01/scaling.md) and [orientation](studies/ARG-01/invariance.md) | Checks for changes of size, pose and straight subdivision |
| [Connected paths](studies/ARG-18/equivalence.md) | A planar comparison that reproduces the corresponding binary path constraints |
| [Orbit feasibility](studies/ARG-19/README.md) | A limit on what a fragment's own state can tell us about a missing ray |
| [Finite ASH reference](baseline.json) | State and translation conventions for testing a proposed encoding |

## Check the starting point

From the repository root with Python 3.12, run

~~~sh
python3.12 docs/ash-runic-geometry/verify_baseline.py
python3.12 -m tools.runic.arg15 --check
python3.12 -m tools.runic.angles.arg20 --check
~~~

These commands replay earlier results. The [approved study plans](plans/README.md#current-investigations) are preserved as registered. The [earlier plans](plans/README.md#sequence-and-dependencies) and [original archive](plans/ASH-Runic-Geometry-Master-Plans.zip) remain available for reference.
