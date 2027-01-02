# ARG-32 · Unified geometric execution and memory

**Protocol · 2 January 2027** · [Previous experiments](../ARG-27-31/README.md) · [Register](../../register/v1/README.md)

Can a geometric program drive a reversible ASH address, retrieve precisely the intended records, preserve execution history and run as an Adinkra IDE workflow? Test the three interfaces on a common trace before considering a product change. Leave the corrected geometry, legacy evidence, ASH core and all upstream products unchanged. Use synthetic vaults only.

## Inputs and decision rules

Each of the 25 original corrected inputs supplies one memory record per rule. Use context 1 for separate crossings and 2 for joined crossings. A stable ID is 100 times the context plus the input number. Cite the exact register event for that input's identity operation. Carry names as display data. A query returns the entire set of IDs matching the state and context, optionally restricted by ID. Zero, one and multiple results mean missing, unique and ambiguous. An unnamed state is a valid result even if the input index contains no record. Never infer a unique drawing from a shared word.

Use the [frozen interpreter and generator](https://github.com/flynn33/ASH-Model/tree/274ab8f51e4e074c6f8ec4cd1bd2e0cfe8492897/tools/runic/language). Keep the full word, Adinkra vertex, residual, step, message, run and context together. Check every transition and reject inconsistent traces. Compare all 256 admissible words and all 16 actions under both rules to the reference, including the 800 recorded events. Include malformed input, wrong context and ID controls. Exercise duplicate and conflicting IDs.

## Common programs

The starting state counts as step zero. Message numbers below are decimal four-bit values. Include all 19 observations, in order, even when repeated.

| Run | Context | Initial state | Actions |
|---|---:|---|---|
| forward | 1 | S036 | 1, 2 |
| swapped | 1 | S036 | 2, 1 |
| direct | 1 | S036 | 3 |
| undo | 1 | S036 | 1, 2, 2, 1 |
| unique | 1 | S000 | 11 |
| through | 1 | S077 | 13 |
| joined | 2 | S078 | 14 |

## Native memory

Exercise the pinned AME C++ and Swift recognition components at revision `0deebd82061947b55558c1fc186eedd633a9dd16` and ASH-Net Swift storage at `eef17dc023732c8897193345d1c3e89f56a3a21f`, both in [ASH Memory Engine](https://github.com/flynn33/ASH-Memory-Engine). Compare direct words, vertex with residual, and vertex alone. Verify scoped and unscoped recognition. Feed candidates into packed resolution with context and ID. Account separately for any external exact filter. Check ambiguous and absent queries, provenance, stable-ID replay, conflicts and retrieval after restart. Save complete paths and check whether histories ending at the same state remain distinct. Document any portability adaptations. Limit conclusions to the interfaces exercised.

## Visual workflow

Use the [Adinkra IDE revision](https://github.com/flynn33/Adinkra/tree/00bb159413fd10d8cc472e0ccfd5582c1c6eca6d) to build a portable workflow for the forward program. Normalize, compile and execute with the actual upstream modules wherever available. Compare output to the common trace. Change layout, change a message, and break a required connection. Distinguish a headless compiler test from a live UI or deployment test. Preserve the board and replay instructions.

## Independent performance test

Use 4 and 32 contexts. Within each four-context group shuffle the 256 even words with seed 320027 plus the workload context count and rotate by 64 positions. In each context leave 64 words absent, give 128 one record each and give 64 three records each. Construct a fresh four-message path to each record and query. For each context, query all 256 words, then query 64 triple matches by correct ID and 64 by an ID from a different context. Verify full ID sets against a separate oracle before interpreting speed.

Compare plain payload, vertex plus residual, and vertex alone with exact verification. Count offsets and record slots in bytes. Count candidate inspections. Measure index build and the in-memory interval from the initial word and four messages to the complete lookup result. Exclude geometric file parsing, fixture creation, display, external engine calls and validation. Warm up and use all six method orders twice. Preserve the raw timings and medians independently of deterministic replay. A speed advantage requires equal correctness and lower median query time at both sizes. Include build and storage tradeoffs. Timings describe this host and workload only.

## Release criteria

Publish this plan before executing the experiments. Retain failures, separate any follow-up tests, and expose reproducible inputs, outputs, source hashes and verification commands. Report separately whether the architecture works, whether the two address representations are interchangeable and whether the split buys performance. No deployment, replacement of a live index, historical inference or physical claim follows from these tests.
