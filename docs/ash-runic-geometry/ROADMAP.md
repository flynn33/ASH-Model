# ASH Runic Geometry roadmap

**Last updated 2026-12-30 · Research version 0.1.0**

[Purpose and scope](README.md) · [Mathematical basis](MATHEMATICS.md) · [Repository tracker](../../ROADMAP.md)

The first study asks whether a mapping fixed on geometric grounds produces more within-orbit pairs than would be expected after relabeling its features. The construction track asks which combinations and transformations can be reproduced from recorded inputs. Both tracks begin with the same source atlas.

| ID | Deliverable | Depends on | Status |
|---|---|---|---|
| ARG-00 | Finite reference and controls | ASH 1.1.0 | complete |
| ARG-01 | Source atlas and transcription rules | ARG-00 | open |
| ARG-02 | Frozen feature map and study protocol | ARG-01 | open |
| ARG-03 | State catalogue and pair audit | ARG-02 | open |
| ARG-04 | Exact comparison and replication | ARG-03 | open |
| ARG-05 | Bindrune and branching experiments | ARG-03 | open |
| ARG-06 | Research report and reproducibility package | ARG-04, ARG-05 | open |

## ARG-00 · Finite reference

Completed 2026-12-30. [Reference values](baseline.json) and [checks](verify_baseline.py) cover the 16 transform words, 512 states, the seven triples and complements, all pair incidences and the permutation design. The two controls distinguish orbit membership from distance. No rune classifications are accepted at this stage.

Run `python3 docs/ash-runic-geometry/verify_baseline.py` from the repository root. A discrepancy stops the check. Resolve it against the canonical code and the published tables before changing an expected result.

## ARG-01 · Source atlas

**First work package.** Build `atlas.json` and a transcription guide. Start with 24 Elder Futhark identities. Assign a separate record to every variant. Prefer dated inscriptions, museum catalogues and scholarly editions with stable identifiers. Retain source links where reproduction rights are unclear.

| Required field group | Information to preserve |
|---|---|
| Identity | Stable rune ID, form ID, transliteration, variant relationship |
| Provenance | Object or edition ID, source URL or page, dating range, region, rights and uncertainty |
| Observation | Original direction, missing or damaged segments, endpoints, junctions and crossings |
| Normalization | Scale, orientation, reflection, stroke splits and a reversible record of edits |
| Review | Independent transcription, disagreements, decision and inclusion reason |

Keep source drawings separate from normalized graphs. Distinguish an intersection from a junction, and an unobserved segment from a confirmed absence. A typeface can illustrate a record but cannot establish its historical form.

**Exit** — Account for every identity, explicitly flag missing evidence and reconcile or preserve transcription disagreements. Select one primary form per supported identity using a documented source-quality rule. Reserve other variants for replication. Keep meanings out of feature selection.

## ARG-02 · Freeze the measurement and study protocol

Prepare `encoding-v1.json` and `protocol-v1.md`. Define a deterministic rule for each of the eight features, including orientation, ambiguous strokes, ties and rejection. Give a geometric reason for assigning the invariant feature to coordinate 8. Derive bit 9 from parity. Record an explicit unrepresentable outcome instead of inventing a stroke.

Before inspecting orbit results, specify the minimum useful coverage, maximum tolerated collisions, any reconstruction tolerance, the primary form list and the matched comparison corpus. Evaluate these representation criteria without using orbit membership. Freeze the input hashes, mapping, exclusions, comparison statistic and decision rule in a dated commit.

**Exit** — A second transcription pass can reproduce the encoded states or document each disagreement. If the map fails its representation criteria, record the failure. Treat a revised map as a new version and reserve fresh observations for confirmation.

## ARG-03 · State catalogue and pair audit

Publish `states.csv` and `pairs.csv`. Include form ID, encoding version, feature bits, integrity bit, representative, syndrome, nearest distance and decode status. For each unordered pair record the difference, its support, code membership, any matching message and whether the forms collide. Preserve excluded cases with reasons.

**Exit** — With 24 primary identities the inventory accounts for 276 unordered pairs, including excluded or missing pairs. Cross-check every eligible result by both equal representatives and difference membership. A proposed Dagaz–Ingwaz relation remains unresolved until both forms have reproducible source geometry. Score a shifted or reflected shape separately unless normalization was specified in advance.

## ARG-04 · Exact comparison and replication

Use the design in [section 4](MATHEMATICS.md#4-a-quantitative-control-for-the-glyph-study). The proposed primary statistic is the number of unordered primary-form pairs with distinct states that share an orbit, restricted to equal bit 8 and three or four differences among bits 1–7. Record the eligible denominator $N$. If $N=0$, report an uninformative test. Repeated state pairs arising from different identities retain their declared multiplicity in every permutation.

- Apply each of the 5,040 permutations globally to the same records. Keep bits 8 and 9 fixed. Check that the 30 line sets have equal multiplicity and the mean count is $N/5$.
- Report the observed count, its excess over $N/5$, the full null distribution and the fraction of counts at least as large as observed. Report ties. A single pair is insufficient evidence.
- Apply the locked procedure to a comparison alphabet of angular non-runic forms matched on stroke count, orientation and junction count. Document matching failures and any remaining imbalance. A similar excess in controls weakens a claim of rune specificity.
- Repeat on reserved variants with the same measurement rules. Report changes when ambiguous cases are excluded. Treat alternate choices of coordinate 8 and any meaning-based comparisons as exploratory unless independently registered.

**Exit** — Release all counts, excluded cases and reproduction commands. State whether the result survives the controls. A null, unstable or uninformative result closes the experiment when fully documented.

## ARG-05 · Construct and test

Compare segment union with cancellation on the same input pairs. Record feature operations, recomputed parity, collisions and whether a result can be drawn. For branching, retain the source state, message, transform and parent for every path. Report unique forms separately from path counts. Label generated forms as modern constructions.

Test single stored-bit faults with a known affine anchor separately from deleting, adding or displacing a drawn segment. Compare recovery of the state with identification of the original form. Recompute features after each physical edit. Use symmetric random bit flips as a control, since their distribution relative to the starting state is identical for all starting glyphs.

**Exit** — A replay reproduces each accepted example and its provenance. Publish failures, ambiguous outputs, rejection rates and any cases where the recovered state cannot identify a unique drawing.

## ARG-06 · Report and reproduce

Package the versioned atlas, encoding decisions, exact tables, analysis, examples and replay instructions. Separate finite results, empirical findings, design choices and symbolic interpretation. Document changes from the registered protocol and unresolved questions.

**Exit** — A clean replay from the frozen inputs reproduces the tables and conclusions. Only independently sourced historical evidence can support claims about original design or intent.
