# What runic geometry contributes to ASH

**ARG-26 · 2 January 2027 · Four completed experiments**

[Plan committed before execution](https://github.com/flynn33/ASH-Model/commit/35d7a34906bccc5764497de868e76e32291db81c) · [Protocol](protocol.md) · [Visual operator chart](operators.svg) · [Replay](#replay)

**Use ordered contacts to describe structure. Use a deliberately designed notation when the goal is to display a precise ASH instruction.** The corrected drawings alone did not supply a general set of ASH operations. The ranking and search comparisons gave no reason to change the ASH reference implementation.

| Question | Finding | Decision |
|---|---|---|
| Can an edit act as an ASH message? | No nonzero translation on the 25 inputs. One conditional message on constructed drawings. | Retain the mathematical condition and the failures. |
| Can geometry carry an ASH state? | A new nine-contact notation read all 512 words and applied all 16 messages to all 256 valid states. | Keep as a reference for visualization and testing. |
| Does turn order improve operator choice? | Geometry and every alternative ranker tied a fixed training choice on all 144 test renders. | Keep the simple comparator for future tests. |
| Can a structural key accelerate retrieval? | Ordered contacts recovered every required record with 1,344 work units per rule. Exact orbit lookup missed half the required IDs. | Test contact keys on other graph families before considering integration. |

## A · Which edits can be translations?

We measured each drawing before and after an edit. The difference must equal one of the [16 masks](../../../../data/codewords.csv) to be an ASH translation. Unchanged words count as the identity, even when their drawings visibly change.

**The 25 corrected inputs.** Counts below are per crossing rule. Both rules gave the same counts. Switching rules changes Othala's state in opposite directions. Treating a crossing as joined permits a turn without breaking either line.

| Edit | Unchanged | Nonzero ASH message | Outside the code | Excluded |
|---|---:|---:|---:|---:|
| Quarter turn | 25 | 0 | 0 | 0 |
| Reflection | 25 | 0 | 0 | 0 |
| Horizontal stretch | 10 | 0 | 15 | 0 |
| Shear | 9 | 0 | 16 | 0 |
| Switch crossing convention | 24 | 0 | 1 | 0 |
| Connect two free tips | 2 | 0 | 30 | 28 |
| **Total** | **95** | **0** | **62** | **28** |

Raidho and Mannaz each admitted a connector that the state did not register. The excluded connectors were collinear at a tip, overlapped a run or made an extra contact. The 157 eligible edits per rule are repeated measurements on the same 25 inputs.

**The 235 constructed inputs.** These comprise 80 chains, 5 crosses, 25 branched staves and 125 sets of three separate lines. Among 1,487 eligible connectors per rule, 22 yielded the same message, `1011`. The 22 occurred on 19 three-line sources and repeated a single state transition. No other edit yielded a nonzero message. Counting both crossing conventions would duplicate these successes.

![A connector in F118 compared with the same 1011 instruction in the designed notation](transition.svg)

**Why only this message can work.** The following argument uses the [eight recorded predicates](../ARG-24/feature-map.json) and the [ASH generator](../../MATHEMATICS.md). It applies to the specified edits on complete straight runs.

1. An invertible affine map preserves incidence, opposite rays, parallelism and cycles. A reflex gap exists exactly when all rays at that contact fit in an open half-plane, also an affine invariant. Only acute, obtuse, perpendicular and parity flags (1, 2, 3, 9) can change. No nonzero codeword has support confined to those positions.
2. Switching the crossing rule can affect the cycle and parity flags (8, 9). No nonzero codeword uses only those positions.
3. A permitted connector turns two degree-one tips into bends. It may change angles, parallelism, cycle and parity (1, 2, 3, 7, 8, 9). Intersecting this support with the code leaves only zero and `110000101`. The latter toggles 1, 2, 7 and 9. The [independent parity-check test](../../../../tests/runic/test_arg26.py) enumerates all 511 nonzero words.

So a successful connector must introduce the first acute bend, first obtuse bend and first parallel pair, leaving cycle status and perpendicularity unchanged. Those conditions are sufficient as well. Adding more permitted connectors preserves those three features. It cannot undo the change. The ASH message itself is reversible.

This condition was derived after inspecting the results. A supplementary test adds an existing perpendicular arm to F118. It verifies `001100000 → 111100101` under the same mask. This example is outside the registered counts.

[6,990 trials, including exclusions](operations.csv) · [Source coordinates](operations-sources.json) · [Counts by family](operations-summary.json)

## B · What information survives encoding?

Two inputs may share a word even though different lines continue through their contacts. The extra bit B counts adjacent pairs of three-way junctions through which a single line continues, then keeps the parity of that count. It separated Fehu from Hagalaz. The equally small control, parity of the number of straight runs, separated four other pairs.

| Inputs sharing a state, counted as unordered pairs | Original | With B | With run-count parity |
|---|---:|---:|---:|
| 25 inputs, through | 7 | 6 | 3 |
| 25 inputs, joined | 6 | 5 | 2 |
| 235 constructions, either reading | 4,540 | 4,540 | 4,540 |

These are record collisions. The count includes geometrically equivalent inputs. All 520 readings retained both the word and B under the combined similarity and line-order check. The extra bit did not generalize as an identifier on these constructions.

![Fehu and Hagalaz differ at the highlighted contacts. The ordered structural query below has two valid answers.](roles.svg)

[All states and comparison bits](states.csv) · [Every shared pair in the register](collisions.csv)

### A deliberately constructed visual language

The nine contacts below implement a separate encoding. The shorter end margin indicates where to start. A terminating tooth is zero and a crossing is one. Change exactly the teeth selected by the mask. The reader recovers order from the geometry even after reflection, scaling, translation and reversal of the line list and endpoints. The ninth bit carries parity. Coordinate 8 stays fixed under every ASH operation.

![All 16 ASH messages as nine-contact instructions, with changed stations highlighted](operators.svg)

- All **512** raw words round-tripped in both tested poses. The reader rejected all nine deliberately malformed examples.
- All **4,096** translations of admissible states matched ASH after geometric editing and re-reading. All **65,536** ordered two-message compositions matched the single combined message on that measured transition table.
- Given the correct orbit, the decoder returned the original for 256 clean cases and corrected **2,304** single-bit errors. It rejected **9,216** double-bit errors. Parity alone detected every single flip and missed every double flip. Without an orbit anchor, the experiment abstained by design.

The last test flips stored bits after reading the lines. It does not test visual damage, camera noise or handwriting. The notation implements the generator by construction. Its value is a readable interface with an exhaustive conformance test. It establishes no historical encoding.

[Raw words and transitions](notation-words.csv) · [Per-orbit recovery](notation-recovery.csv) · [Malformed layouts and totals](notation-summary.json)

## C · Does geometry help choose a reconstruction?

We trained on four renderings of each of the 25 corrected inputs. Testing used 36 fresh diagrams in three families, each with four renderings. Ranking saw only the 24 × 24 source and its candidates. Scoring used the withheld 48 × 48 target. All methods covered all 144 cases. Each render had 16 operator messages and 12 distinct pixel outputs.

| Mean squared error, lower is better | Default ASH | Fixed training choice | Geometry and all other selectors | Best available with target known |
|---|---:|---:|---:|---:|
| Meshes | 0.02302032 | 0.02192727 | 0.02192727 | 0.02192603 |
| Stairs | 0.01071554 | 0.01018346 | 0.01018346 | 0.01018280 |
| Branching trees | 0.01415632 | 0.01333581 | 0.01333581 | 0.01333581 |
| **All families** | **0.01596406** | **0.01514885** | **0.01514885** | **0.01514821** |

The default picked `0000` throughout. The best fixed training operator `0001` dampens isotropic detail. It won on all 36 sources after averaging variants, reducing error by **5.11%** overall and capturing **99.92%** of the available improvement. Only five renders had a better choice, `0101`.

Adding geometric features changed the edge predictor's scores in 144 cases. Using ordered turn densities across the four levels of 81 paths changed scores in 70 cases relative to the mean-density control. Neither changed a winner. The edge model, geometric model, canonical prior, mean-density and ordered-density arms all picked `0001`. There was very little room to beat it. A future test of path order needs a wider range of useful operators and genuinely varied winners.

[Choices and errors](ranking.csv) · [All training and test candidate errors](ranking-candidates.csv) · [Paired comparisons](ranking-summary.json)

## D · Does ASH improve structural retrieval?

Each crossing convention had 450 records and 552 queries. Each of 225 supported patterns had two correct records. The 327 unsupported queries included omitted patterns and longer patterns. A full incidence check verified candidate IDs and agreed with the generator. The two conventions gave identical totals. All methods returned zero false IDs and zero spurious answers for unsupported queries.

| Key | Required IDs found / 450 | Bucket probes | Records inspected | Total work |
|---|---:|---:|---:|---:|
| Full scan | 450 | 0 | 248,400 | 248,400 |
| Exact features or ASH orbit | 225 | 552 | 115,740 | 116,292 |
| Exact features or orbit with B | 225 | 552 | 58,907 | 59,459 |
| Hamming radius two | 450 | 20,424 | 248,330 | 268,754 |
| Hamming radius two with B | 450 | 20,424 | 126,753 | 147,177 |
| B alone | 450 | 552 | 126,790 | 127,342 |
| Four ordered bits | 450 | 552 | 20,008 | 20,560 |
| Eight ordered bits | 450 | 552 | 1,448 | 2,000 |
| Eight ordered bits with B | 450 | 552 | 1,106 | 1,658 |
| **Nine ordered bits** | **450** | **552** | **792** | **1,344** |

One work unit means one bucket probe or one candidate inspected. This is an operation count. Every index used 1,926 bytes for offsets and postings, excluding shared records, code constants and runtime overhead. A scan has no index. The [full comparison](retrieval-summary.json) gives all 14 methods, including packed sizes and multiple-answer counts.

**Why order won.** A mixed-angle query shares the perpendicular flag with the vertical record and loses its oblique partner under exact state and orbit filtering. The ordered key reads T or X along the backbone in a canonical direction, prepends a length marker and keeps the low bits. This directly represents the query's defining property. It retrieved every pair and cut measured work by 99.46% versus scanning. Even a four-bit ordered key retained both answers. General graphs may lack a unique backbone.

[Record and query inventory](retrieval-inventory.csv) · [Every query outcome](retrieval-queries.csv)

## Replay

Run from the repository root with the [test dependencies](../../../../requirements-test.txt) and the source package installed, or set PYTHONPATH to src. The byte comparison uses the recorded software and inputs. Runtime measurements are separate.

~~~sh
python3.12 -m tools.runic.applications.arg26 --check
python3.12 -m tools.runic.applications.arg26 --rebuild NEW_DIRECTORY
python3.12 -m tools.runic.applications.arg26 --time
python3.12 -m pytest tests/runic/test_arg26*.py
~~~

- [Input hashes](inputs.json) bind the plan, corrected data and reference routines. [Evidence hashes](manifest.json) cover the [experiment scripts](../../../../tools/runic/applications), tests and generated tables. Rebuild requires a new directory. Keep binary columns as text, including leading zeros.
- **Timing observations.** Linux x86-64, Python 3.12.16, NumPy 2.3.5, one OpenBLAS thread. On 144 test renders the median of three runs was 1.414 s for the reference pipeline plus 0.153 s to compute all additional scores together on existing candidates. This excludes training and rasterization. On 1,002 diagrams per rule, one extraction pass took 1.34–1.35 s for graph construction, 0.067–0.080 s for contact verification, 0.898–1.049 s for the feature map, 0.008–0.019 s for B and 0.011–0.015 s for ordered roles. Timings depend on the host and are excluded from the work comparisons.
- **Scope.** These are finite, deterministic tests. The additional connector witness and mathematical characterization followed the initial run. No registered arm was removed. The ASH core, input drawings, historical comparisons and original masks remain unchanged.
