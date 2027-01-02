# ASH Runic Geometry phase plans

**Version 0.5.0 · 2 January 2027** · [Roadmap](../ROADMAP.md) · [Geometry inputs](geometry-inputs.json) · [Evidence](../studies/progress.md)

## Current investigations

Start with the corrected drawings in the [pinned input revision](https://github.com/flynn33/ASH-Model/commit/2f8c8ca55fbab45fe2641cf0f1ffb5492c65f373). Only the dependencies in this table apply to the new studies. All are plans, with no new results claimed.

| Plan | Input | First deliverable |
|---|---|---|
| [ARG-21 · Angles on a shared line](ARG-21.md) | ARG-15 placements and ARG-20 contacts | A comparison of local openings and linked directions |
| [ARG-22 · Repeated turns and symmetry](ARG-22.md) | 21 | Exact two-turn patterns and coverage of all 28 position pairs |
| [ARG-23 · What angles determine](ARG-23.md) | 21 | Direction recovery and counterexamples to shape uniqueness |
| [ARG-24 · ASH comparison](ARG-24.md) | 22 and 23 | A geometry-only feature audit before orbit access |
| [ARG-25 · Predict a missing direction](ARG-25.md) | 22 and 23, plus 24 for ASH | A masked geometric challenge and paired forecasts |

## Execution contract

1. **Freeze.** Before scoring each phase, commit its dated protocol, input digests, exact comparison, denominators, controls, transformations, tie rules, failure criteria and planned outputs. Use the existing [input list](geometry-inputs.json) as the starting point. Keep position IDs and input digests for replay. No position ID is a feature.
2. **Measure.** Use exact rational coordinates and reduced dot and determinant pairs. Preserve declared topology and every alternative. Reject collapsed segments, duplicate rays and unsupported turns with reasons. An unresolved input is distinct from a known empty result. Retain angles around a free crossing without connecting its paths.
3. **Check invariance.** Test the nine positive rational scales in the input list, nonzero translation, rotation with cosine 3/5 and sine 4/5, whole reflection, endpoint reversal and exact straight subdivision. Give a general invariance argument as well. Verify reversed traversals, degenerate inputs and one deliberately inconsistent example. A false separation of equivalent drawings stops interpretation.
4. **Review.** A second implementation or independent derivation must reproduce the decisions. Label machine checks. Publish complete denominators, rejected cases, counterexamples and results with no gain. Never count different assignments, readings or transformations of one drawing as independent replications.
5. **Release.** Use Python 3.12 for reproducible research scripts and tests. For study NN place the new analysis in `tools/runic/geometry/argNN.py`, tests in `tests/runic/test_argNN.py` and outputs under `docs/ash-runic-geometry/studies/ARG-NN/`. Supply `--rebuild` to a fresh directory and `--check` for a read-only comparison. Each release needs a short report and a SHA-256 inventory of inputs, code, tests and outputs, excluding the inventory itself and the repository certificate. Keep earlier inventories and the canonical ASH implementation unchanged.

These are planned paths. The current [baseline commands](../README.md#check-the-starting-point) are available now. Run `python3.12 tools/run_proof_suite.py` after source edits and `python3.12 -m pytest tests/runic tests/test_local_verification.py` before publishing. For the prediction phase, separate the public challenge from the answer release.

## Earlier program

The tables below preserve the previous plan IDs. Deferred work is outside the current queue. The dependencies and original criteria on those pages apply only to those plans. [Earlier plan index](https://github.com/flynn33/ASH-Model/blob/2f8c8ca55fbab45fe2641cf0f1ffb5492c65f373/docs/ash-runic-geometry/plans/README.md) · [Original archive](ASH-Runic-Geometry-Master-Plans.zip)

## Sequence and dependencies

| Plan | Study | Requires | Research status |
|---|---|---|---|
| [ARG-00](ARG-00.md) | Finite reference and controls | ASH 1.1.0 | complete |
| [ARG-01](ARG-01.md) | Source atlas and transcription rules | [ARG-00](ARG-00.md) | deferred |
| [ARG-02](ARG-02.md) | Frozen feature map and study protocol | [ARG-01](ARG-01.md) | deferred |
| [ARG-03](ARG-03.md) | State catalogue and pair audit | [ARG-02](ARG-02.md) | deferred |
| [ARG-04](ARG-04.md) | Exact comparison and replication | [ARG-03](ARG-03.md) | deferred |
| [ARG-05](ARG-05.md) | Bindrune and branching experiments | [ARG-03](ARG-03.md) | deferred |
| [ARG-06](ARG-06.md) | Research report and reproducibility package | [ARG-04](ARG-04.md), [ARG-05](ARG-05.md) | deferred |
| [ARG-07](ARG-07.md) | Higher-dimensional projections | [ARG-01](ARG-01.md), [ARG-02](ARG-02.md) | deferred |
| [ARG-08](ARG-08.md) | Ætt algebra | [ARG-03](ARG-03.md) | deferred |
| [ARG-09](ARG-09.md) | Fano plane incidence | [ARG-03](ARG-03.md) | deferred |
| [ARG-10](ARG-10.md) | Runic operators | [ARG-03](ARG-03.md) | deferred |
| [ARG-11](ARG-11.md) | Semantic algebra | [ARG-03](ARG-03.md), [ARG-10](ARG-10.md) | deferred |
| [ARG-12](ARG-12.md) | Dimensional comparison | [ARG-07](ARG-07.md) | deferred |
| [ARG-13](ARG-13.md) | Adinkra correspondence | [ARG-03](ARG-03.md) | deferred |
| [ARG-14](ARG-14.md) | Predictive reconstruction | [ARG-02](ARG-02.md) and the selected model | deferred |

## Follow-up studies

| Plan | Question | Original scope | Status |
|---|---|---|---|
| [ARG-15](ARG-15.md) | Does junction order distinguish otherwise equal measurements? | Corrected development segments and constructed controls | complete |
| [ARG-16](ARG-16.md) | Can an unseen form be matched to the right identity? | Stage 1 identity audit only | deferred |
| [ARG-17](ARG-17.md) | Can supported endpoint or graph choices change a bit? | Original [ARG-02](ARG-02.md) map | deferred |
| [ARG-18](ARG-18.md) | Which constraints change connected paths? | Constructed paths and independent planar replay | complete |
| [ARG-19](ARG-19.md) | Does an ASH rule improve masked prediction? | Original [ARG-14](ARG-14.md) challenge | deferred |
| [ARG-20](ARG-20.md) | What do intersection angles and their order retain? | Corrected ARG-15 placements and constructed families | complete |

[Results and limitations](../studies/progress.md#follow-up-questions) · [Shared review rules](#execution-contract)
