# ARG-17 · Stability of the eight geometric bits

[Roadmap](../ROADMAP.md#next-research-phases) · [Shared review rules](README.md#follow-up-studies)

**Open · Requires the frozen ARG-02 map.** Could two equally supported readings of the same form yield different states, even when the recorded central coordinates give the same answer?

## 1. Lock inputs before orbit access

Register the audit with [ARG-02](ARG-02.md). Pin the geometry-only predicates, the rationale for coordinate 8, thresholds, units, rejection rules, source versions and permitted transformations. Run the audit on masked records after the map is frozen and before inspecting ARG-03 outcomes. Withhold names, meanings, expected pairs and orbit information. Use constructed examples for advance testing of the audit procedure.

## 2. Evaluate complete alternatives

For each form retain every admitted contact graph and the joint domain of its endpoint placements. Shared vertices must move consistently. Preserve gaps as unknown. Evaluate all eight predicates on the same placement. Derive coordinate 9 by parity for each accepted payload.

Record attainable payloads, explicit rejections and outstanding uncertainty. Never assemble a state from eight individually possible answers without a common witness. Keep a conservative outer bound separate from the set of demonstrated states.

## 3. Classify stability

| Decision | Required evidence |
|---|---|
| Stable | At least one valid placement and proof that every admissible case returns the same state |
| Variable | Two admissible witnesses with different accepted states |
| Acceptance varies | Both an acceptance witness and a rejection witness |
| Always rejected | At least one feasible placement and proof that every admissible case is rejected |
| Unresolved | Incomplete bounds, missing support or no established feasible placement |

Flag both kinds of variation when both occur. A stable bit 8 fixes one property of the state. It cannot establish that two states share an orbit.

## 4. Stress the implementation

Test exact threshold equality and either side, singular inputs, a shared endpoint, contradictory contacts and a case where two possible bit values cannot occur together. Verify all 256 parity extensions. Recheck uniform scaling with the uncertainty radii scaled as well. Apply the registered orientation and reflection policy. Require an explicit reason when a reading cannot be represented.

## 5. Review

Publish `domains.json`, `states-by-form.csv`, `witnesses.json` and a per-bit sensitivity table. Report the stable fraction of all eligible forms, coverage, disagreements between readers and losses by cause. Include unresolved forms in the accounting. A second implementation must check the witnesses and bounds. Apply the predeclared ARG-02 quality limits. Preserve a failed version and use fresh confirmation evidence after any revision. Keep the original ARG-03 inventory and ARG-04 denominator rules intact.
