# ARG-23 · What angles determine

**After ARG-21 · Can run alongside ARG-22** · [Roadmap](../ROADMAP.md#next-research-phases) · [Replay rules](README.md#execution-contract)

**Question.** Given only incidence, contact order and the angles between the rays, which directions and proportions can we recover? Identify exactly where relative length supplies additional information.

## 1. Hide the coordinates

Prepare an input containing the graph, continuity, order along each line, cyclic ray labels and exact directed sectors from [ARG-21](ARG-21.md). Remove coordinates, distances, fractions locating a contact, absolute bearings, scale and names that encode a location. Keep a separate scoring key. Extract constraints once from the fixed geometry. Do not adjust the source drawing.

Use the path at 24, the loop at 22 and the two contacts at 09 as the main examples. Include the single segment at 11, a subdivided straight run, the free and joined X and all three [stepped paths](../studies/ARG-15/README.md#why-the-stepped-paths-still-tie).

## 2. Recover directions

Set one directed edge along the positive horizontal axis. Propagate directed turns by complex multiplication around a spanning tree of the angle constraints. Every second route to a known direction must agree exactly. Keep a single global reflection choice. Test a deliberately inconsistent loop and require a contradiction report identifying the conflicting path.

For a crossing, distinguish a known relative angle from permission to turn. Orientation constraints may relate strokes that remain disconnected in the path graph. If the constraint graph splits, record the unconstrained relative rotations. Do not align each component to the scoring key.

## 3. Find the freedom left

For each oriented piece $e=(i,j)$ write $p_j-p_i=t_e d_e$, where $d_e$ is its recovered rational direction and $t_e>0$. A geometric contact can use a common coordinate while the graph still keeps two crossing paths separate. Remove global translation and one scale by choosing one origin and fixing one nonzero coefficient. Impose contact order and cycle closure.

First solve the linear equalities exactly. A free coefficient alone does not show that two valid drawings exist. Validate positive lengths, distinct positions except for declared coincident points such as the two paths of a free crossing, the specified intersections and the absence of new contacts. For each assignment publish one of the following.

- **Determined up to similarity.** Prove uniqueness under the stated transformations and check it against all squared vertex distances divided by squared diameter.
- **Multiple shapes.** Supply two valid placements with the same angle and incidence records and different normalized distance tables under every allowed correspondence.
- **Inconsistent or unresolved.** Give a contradiction certificate or state which condition remains undecided. Search exhaustion cannot certify uniqueness.

## 4. Add relative lengths only where needed

Keep the angle-only result. In a separate column add one ratio at a time, starting with pairs of incident pieces. Use $\lVert e_i\rVert^2/\lVert e_j\rVert^2$ with nonzero denominator. Choose the pair order from the graph before looking at the reference coordinates. Report the first sufficient set and any surviving freedom. Call a set minimal only after ruling out all smaller subsets of the declared ratio list.

The stepped paths must retain their known angle-only ambiguity. A check with their relative run lengths should distinguish the central step from its two reflected or rotated alternatives. Verify that resizing leaves all decisions unchanged.

## 5. Decision and handoff

Publish `angle-inputs.json`, `directions.csv`, `freedom.json` and `counterexamples.svg`. A second calculation checks every proposed solution against the complete graph and angle lists. Report direction recovery, full shape recovery and unresolved cases separately. Send the ambiguity examples and allowed symmetries to [ARG-24](ARG-24.md) and [ARG-25](ARG-25.md).
