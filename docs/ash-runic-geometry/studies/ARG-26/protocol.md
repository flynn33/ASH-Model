# ARG-26 · Test plan for ASH applications

**2 January 2027 · Plan before execution** · [Starting observations](../../ASH-APPLICATIONS.md) · [Fixed register](../../register/v1/README.md)

The four questions below concern the ASH Model itself. The [historical and interpretive questions](../../ROADMAP.md#saved-for-later) stay separate. Preserve all inputs and earlier outcomes. No change to the reference model is part of this study.

Use the [corrected centerlines](../../register/v1/drawings.json) I01–I25 once each. I25R is a mirror check. Preserve complete lines and use exact arithmetic for contact decisions. Recompute [ARG-24](../../../../tools/runic/geometry/arg24.py) under through and joined crossing conventions, comparing both to the register. Count the two conventions separately. The 25 inputs are known development examples. Synthesized fixtures are finite challenges, with variants grouped by source. They do not estimate performance on inscriptions, operational memory or general images.

## A · Can an operation on a drawing stand for a translation?

Define edits before looking up the difference. Rotate a quarter turn, reflect, double the horizontal scale, shear by adding y to x, switch crossing convention and try one straight connector between each pair of degree-one tips. Reject connectors with extra intersections, overlap or a straight continuation at either tip. Retain the reasons. Include 3-step paths with slopes from −2 through 2 and distinct successive slopes, centered crosses, two branches on a common staff and three separate short lines with varying slopes. No edits to the originals.

For each trial tabulate the before and after words, changed coordinates and message if one exists. Separate zero, valid nonzero and outside-code differences. A fixed nontrivial instruction requires the same nonzero difference throughout its declared domain. Prove any general exclusion using the generator and geometric invariants. Identify rules restricted to special inputs as such. Check composition separately from visual resemblance.

## B · Can a geometric representation preserve more information?

Count pairs sharing a state before and after an extra bit. On each run, count adjacent vertices that are both three-ray junctions interior to that run. Take the parity of the sum over runs. An intervening crossing breaks adjacency. Test whole-drawing similarities, order reversal and a same-cost control using parity of run count. Report the remaining pairs. Use the same rule on fresh families in A and D. Distinguish record identity from geometric equivalence.

Separately build an explicit visual notation as an engineering control. Put nine perpendicular contacts on a spine with end margins 1 and 2. T means zero, X means one. Require exact readback on 512 words under reordered, reversed and transformed centerlines. Include invalid layouts. For 256 admissible states test all 16 operations by changing contacts, reading back and checking composition. Enumerate zero, one and two read-bit flips per valid state with its orbit known, compare with parity alone and withhold correction without an anchor. This codebook is designed. Its success cannot establish that the original glyphs encode ASH.

## C · Does geometric information improve branch choice?

Generate 16 candidates with the current depth-four reference pipeline, retaining all 81 path weights. Use 25 corrected sources for training. Test only on fresh meshes, stairs and branching trees, 12 sources per family. Render each source at two widths (1.5 and 3 pixels) and two offsets (zero and half a pixel on both axes). Supersample fourfold to 48 × 48, average to 24 × 24. Only the latter enters selection. First measure the gap to the best available candidate on the high-resolution target.

Compare current selection, best fixed training choice, an edge-only predictor and an augmented predictor using local ray, turn and junction counts. Fit standardized ridge regression with intercept and unit penalty to each message's training mean squared error gain over 0000. For an additional arm add log prior times one tenth of training mean best available gain. For the path-order test compute turn density q on foreground sites in each horizontal quarter (threshold 0.25, two separated nonopposite groups, empty quarters zero). Multiply each path weight at each step by 1 + q for a turn or 2 − q for straight. Pool and normalize by message. Compare with repeating the four-quarter mean. Resolve ties by smaller message.

Report mean squared error, per-family coverage, paired outcomes, failures, observed runtime and oracle gap. Prefer a change only if it improves on the simpler comparator overall and in every family. Attribute path order only against its mean control. Count sources, not offsets, as independent design units. Do not tune on evaluation targets.

## D · Can ASH retrieve structural records with less work?

Generate single-spine diagrams with ordered T/X contacts, lengths 3–8 modulo reversal. Omit every fifth canonical pattern within each length. Store two records with different tooth angles for every included pattern. Query with a fresh mixed-angle drawing. Include all omitted patterns and all length-nine patterns as negatives. Both crossing rules get their own tests. Verify IDs against the full ordered incidence and crossing roles, and independently against the generator. Preserve multiple valid records.

Compare scans, exact feature keys, radius-two Hamming lookup on parity-valid words and orbit keys. Test the extra bit from B with and without ASH. Include simple ordered role keys with a length sentinel truncated to comparable widths. Use the same direct-address allowance of 512 buckets, 16-bit offsets and record IDs. Report packed costs too. Count bucket probes plus records inspected, missed and false IDs, ties and unsupported queries. Use a common final structural check. Prefer a method only if it saves work at equal accuracy and storage. Record extraction costs outside the probe metric. This is an offline index experiment.

## Decision and release

Publish the protocol first. Preserve adverse results and per-case tables. Use deterministic replays, source hashes and separately labeled timing observations. Record any deviations. A result that only reproduces a property of the code, a hand-built convention or a gain also available from ordinary geometry does not establish an ASH-specific advantage. Keep all proposed integrations experimental.
