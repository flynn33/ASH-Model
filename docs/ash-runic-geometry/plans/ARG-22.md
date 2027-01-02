# ARG-22 · Repeated turns and symmetry

**After ARG-21** · [Roadmap](../ROADMAP.md#next-research-phases) · [Replay rules](README.md#execution-contract)

**Question.** Do the same ordered angle relationships occur in different parts of a drawing or in more than one corrected drawing? Identify the shared runs and the exact transformation for each match.

## 1. Define the unit before searching

Use the fixed graphs and signed turns from [ARG-21](ARG-21.md). A path traverses adjacent straight pieces and may change runs at a junction. An unjoined crossing permits straight passage only. Suppress zero turns in the turn sequence while retaining the traversed pieces. Disallow an immediate reversal and repeated edges. A path may close once at its start.

The primary pattern is **two consecutive nonzero turns** on a path whose turns share one straight run. Compare the two turn keys and the contact roles across paths. Run IDs locate evidence only. Keep bend, branch and through-line roles distinct. Use the exact reduced pairs for directed turns. For the reverse traversal reverse the sequence and negate the signed turns. For reflection negate all signs together. Canonicalize the whole path under these actions. Never independently reflect its individual turns.

## 2. Search all eligible paths

1. Enumerate every occurrence and record its position, graph choice, ordered pieces, rays and angle keys. Collapse duplicate traversals of the same support. For cycles, identify whole-cycle descriptions differing only by choice of start.
2. Within a drawing, separate repetitions on disjoint edges from those sharing an edge. Identify matches induced by a symmetry of the whole drawing by checking its distance-preserving vertex permutations.
3. Across drawings, publish all 28 unordered position pairs, including those lacking an eligible path. For each pair report exact common patterns, patterns unique to each member and whether changing a supported graph changes the verdict. Count distinct positions carrying a pattern, independently of occurrence counts.
4. Separately enumerate three-turn chains and complete simple cycles. For each, compare the composed turn with the terminal bearing. Flag opposite sectors, supplements, complete turns around a point, the turning sum of a simple closed path and other consequences of construction. A required identity is a check, never a recurrence finding by itself.

## 3. Compare with controls

Use the [120 branch permutations](../studies/ARG-20/protocol.md#constructed-comparisons) to vary order while preserving the local angle inventory. Run the identical extractor on each. Group by the unordered local angles before comparing ordered paths. Report how many orderings retain each repeated pattern. Include a mirrored whole drawing and an example with only one local tilt reversed.

Use a separate comparison of **shape alone** by dropping contact roles. If the primary comparison has no eligible pair, leave that outcome intact. Do not promote the secondary comparison afterward. Display frequencies for each finite family separately.

## 4. Classify the matches

Distinguish a guaranteed identity, a relationship imposed by a constructed example, a repeat under a whole-drawing symmetry, and a repeat beyond those explanations. If multiple explanations apply, record them all. For every graph-dependent match give one assignment that supports it and one that does not. Keep cases with an unresolved required path unscored.

The primary table carries one entry per position pair. Mark a robust match only when at least one **same** qualifying pattern is present across all complete alternatives of both drawings, with no unresolved alternative affecting that pattern. Also retain the union of possible matches. No angle rounding or nearest-angle substitution.

## 5. Decision and handoff

Publish `paths.json`, `recurrences.csv`, `symmetries.json` and `order-controls.csv`. Independently regenerate the paths by traversing the incidence graph from each edge in both directions. Verify every reported matched path directly from endpoint vectors and replay all exclusions.

Freeze the robust cross-position pairs before [ARG-24](ARG-24.md). An empty list is a valid answer. It rules out an orbit comparison on that relation in this set. Keep the constructed comparisons and [prediction test](ARG-25.md) available.
