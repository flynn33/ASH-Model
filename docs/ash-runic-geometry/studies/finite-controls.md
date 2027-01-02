# Exact controls for the finite runic studies

**2 January 2027 · Synthetic rehearsal only**

[Rehearsal protocol](controls/protocol.md) · [Finite mathematics](../MATHEMATICS.md) · [Phase plans](../plans/README.md)

The 24 marked stars exercise one shared pipeline. The six modules below also provide separate test fixtures with known outcomes, including missing slots, repeated states and dependent pairs. All calculations here use exact integers and rational numbers. A small tail fraction on a deliberately engineered input has no historical interpretation.

## Reproduce the checks

Run from the repository root in the Python 3.12 test environment. Each module prints results from its own synthetic fixture. The joint rehearsal uses the marked rays from ARG-02, so its counts differ from the standalone fixtures.

~~~sh
python3.12 docs/ash-runic-geometry/verify_baseline.py
python3.12 -m tools.runic.arg03
python3.12 -m tools.runic.arg04
python3.12 -m tools.runic.arg08
python3.12 -m tools.runic.arg09
python3.12 -m tools.runic.arg10
python3.12 -m tools.runic.arg11
python3.12 -m pytest tests/runic/test_arg03.py tests/runic/test_arg04.py tests/runic/test_arg08.py tests/runic/test_arg09.py tests/runic/test_arg10.py tests/runic/test_arg11.py
~~~

These checks use the repository generator, decoder, parity and syndrome conventions. The numbered tests check the implementation against control cases. A research release still requires the source evidence, independent review and registration specified in the relevant plan.

## States and the exact orbit comparison

[ARG-03](../../../tools/runic/arg03.py) requires 24 unique identity slots. Each row names its form, observation and family. A missing state requires a reason. Leading zeros matter. The audit checks nine-digit even words against the reference table and compares every measured difference with both syndrome equality and equality of minimum representatives. A repeated state gets its own collision class. Every unordered identity pair survives in the output, including the reasons for omitted measurements.

For [ARG-04](../../../tools/runic/arg04.py) two distinct states must agree at coordinate 8 and differ on exactly three or four mutable coordinates. Replace each four-point difference by its three-point complement within coordinates 1 through 7. This gives an equivalent incidence test for every eligible pair. Retain a repeated triple once per contributing pair.

The permutation routine applies one common relabeling to all occurrences. For efficiency it scores against the inverse image of the seven lines. The optional trace follows the lexicographic order of the permutations of 1 through 7. An independent exact cover search starts with all 21 point pairs, chooses the first uncovered pair and branches over possible third points. Each selected triple removes its three pairs. The 30 covers must agree with the 30 permutation designs, each of multiplicity 168. The direct bit permutation test independently moves every coordinate of every eligible control difference.

| Input | Eligible pairs | Observed hits | Null mean | Upper tail including ties |
|---|---:|---:|---:|---:|
| Six measured fixture slots, 18 missing | 6 | 6 | 6/5 | 1/5 |
| All 24 marked stars | 74 | 16 | 74/5 | 4/15 |

The standalone example has only one effective triple despite six hits. Its 276 pairs include 261 with missing states, one collision and eight other distinct pairs. The marked stars have 202 other distinct pairs. Of 5,040 relabelings, 1,008 tie their observed count and 336 exceed it. The excess in the hit rate is $3/185$. A zero denominator produces no rate or tail.

The sample comparison function accepts preassigned control slots, checks the declared stroke, orientation and junction strata and rejects overlapping source families. It reports the separate full and shared-slot denominators. This rehearsal supplies no matched historical cohort, independent replication or population uncertainty estimate.

## Groups of eight

[ARG-08](../../../tools/runic/arg08.py) builds $K$ both from the first three generator rows and by filtering for zero coordinate 9. For each proposed group, a repeated state or incompatible observed pair refutes exact agreement even if other positions are missing. Two internally compatible partial groups occupying the same translate also preclude three distinct translates. A compatible group with missing positions remains unresolved.

For the partial test, hold the missing positions fixed. Suppose the three groups have $n_1,n_2,n_3$ measured slots and $m$ measured identities in total. Each allocation has the same number of within-group orderings, so the exact null needs $m!/(n_1!n_2!n_3!)$ equally weighted assignments. For counts $b=(b_1,b_2,b_3)$ define $B(b)=\sum_i\binom{b_i}{2}$. Let $b_T$ count assignments from a translate and $b_x$ those from a particular state. The hit count equals

$$
\sum_T B(b_T)-\sum_x B(b_x).
$$

The first sum counts pairs in the same translate. The second removes repeated states. The dynamic program allocates all copies of one state at a time, weighting each allocation by its multinomial coefficient. It combines these distributions within a translate, adds the translate contribution, then combines translates subject to remaining capacities. This keeps distinct identities with repeated states separate during shuffling. A direct six-identity permutation check exercises both duplicates and missing slots.

The three complete groups give 84 possible pairs and 9,465,511,770 assignments. A deliberately exact partition into three distinct translates attains 84 hits in six assignments, one per ordering of the three translates. Grouping the marked stars by number of rays refutes exact agreement. Only four of 84 pairs contribute and the inclusive tail is $36097/187473$. No ordering was selected by these counts.

## Independent event extraction

[ARG-09](../../../tools/runic/arg09.py) accepts a segment-to-feature map per object and form. Retain only unambiguous junctions of exactly three segments assigned distinct features in 1 through 7. Record crossings, ambiguities, wrong arity, unmapped segments and repeated features separately. A contact-free form stays in the inventory. The event digest includes the rule, forms and extraction. Check it before joining the line table. A digest can verify consistency but cannot establish when a dataset was sealed.

The standalone fixture enumerates all 35 triples. Seven hits cover all 21 point pairs under every relabeling. This constant statistic cannot discriminate among designs. By contrast, repeating one line seven times still covers only three pairs. The marked stars give five usable events, one hit, three covered pairs and an inclusive tail of $4/5$. Eight two-ray contacts fail arity and three three-ray contacts include feature 8. All stars come from one construction. Separate object summaries and one occurrence per triple per object expose clustering.

## Transfer and invented labels

[ARG-10](../../../tools/runic/arg10.py) treats each batch as one directed relation. A zero difference or forbidden mask causes abstention. The positive reference difference is 101010100 from message 0010. The negative reference difference 101010010 fails membership despite the same weight. Forecasts accept only the two training states, a new input state and design metadata. The score routine checks the forecast digest before consulting the drawing catalogue. The exercise verifies 4,096 inverse identities and 65,536 composition identities, including the neutral mask.

Three independent synthetic applications produce two state hits. One of those states has two candidate drawings, leaving one unique identification. A reversal, a shared identity and a same-family copy each cause abstention. Shuffling targets within the two declared strata gives zero or two hits with equal weight. The reference state fixtures have no independently measured shapes for a nearest-shape baseline. No blind empirical transfer has been attempted.

[ARG-11](../../../tools/runic/arg11.py) uses two **invented annotation columns**. There were no human readers, historical glosses or actual independent judgements. The example has seven jointly labelled records and one abstention. Agreement is $6/7$, agreement expected from the two marginals is $26/49$, and Cohen's $\kappa$ is $16/23$. Constant equal labels have undefined $\kappa$ because the denominator vanishes.

The consensus comparison excludes shared identities and shared provenance. An inadmissible or zero operator remains in the denominator of independent comparisons and cannot score. The red category yields one recurrence among three comparisons. Moving whole identity labels within strata of sizes 3, 3, 1 and 1 yields exactly 36 permutations. Four tie the observed count. The empty green category has no rate. The separate annotation columns give different red denominators, six and three. These fixtures exercise arithmetic and exclusions only. No empirical multiplicity decision or historical claim follows.
