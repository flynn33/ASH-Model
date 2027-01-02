# ARG-18 · Connected paths and projection equivalence

[Roadmap](../ROADMAP.md#next-research-phases) · [Shared review rules](README.md#follow-up-studies)

**Open · Constructed controls can start now.** The [origin-edge test](../studies/controls/README.md) gave identical 9D and planar fits on all 26 targets. What extra restrictions arise when consecutive edges have to share a valid vertex?

## 1. Define two planar comparisons

Fix a matrix $M$ with planar columns $m_i$. For every binary vertex $x$,

$$
Mx=\sum_i x_i m_i.
$$

A planar model retaining those subset sums, the binary labels and the same one-bit transitions reproduces the projected cube exactly, including paths away from zero. Use it as an independent implementation check. Preserve distinct labels even when their projected positions coincide.

The second planar model takes any signed step from the same columns while respecting the observed drawing's shared vertices. It drops binary occupancy. Under the same alignment and loss it contains every legal projected path. Its unrestricted minimum training error can therefore be no worse than the cube's.

## 2. Build decisive fixtures

Use fixed, distinct, nonparallel columns $a,b$ and labelled directed steps. Start at the zero vertex. Repeat with translated drawings. For a legal binary path, reverse it from its final vertex. In a separate three-column fixture set $c=a+b$.

| Steps or condition | Expected behavior |
|---|---|
| $+a,+b,-a,-b$ | All three implementations close a four-edge cycle. |
| $+a,+b,+a$ | The unrestricted model accepts it. The binary models must reject the second positive use of the occupied coordinate. |
| Labels `110` and `001` both project to $a+b$ | Retain both until a transition or a registered incidence rule resolves the choice. |
| Two routes to a shared graph vertex | A binary fit requires a single consistent vertex label there. |

Unlabelled targets require a search over all permitted assignments. A failed choice of labels cannot rule out the whole drawing.

## 3. Audit the search

For small exact fixtures enumerate every assignment independently. Compare feasible labels, transitions, losses and all ties against the subset-sum implementation. Then apply the same registered search budget and record exhaustion separately from proven infeasibility. Log matrix coefficients, alignment, vertex reuse, crossing policy and trial counts.

## 4. Decide what can be tested

Require exact agreement with the equivalent implementation. A discrepancy stops interpretation until resolved. If removing occupancy never changes admissible completions, the chosen challenge cannot distinguish the models. Otherwise select a masked prediction task with multiple legal planar completions and publish its selection rule before opening any independent targets.

## 5. Review

Publish `paths.json`, `assignments.csv` and `equivalence.md`. Keep constructed controls separate from historical scores. Carry any informative comparison into [ARG-07](ARG-07.md) and [ARG-12](ARG-12.md) only after their prerequisites. Register 8D, 9D, 10D and planar competitors before seeing their common test errors. A benefit of binary occupancy alone cannot select nine dimensions or establish an ASH code effect.
