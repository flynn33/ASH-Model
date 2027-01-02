# What a geometric ASH instruction can recover

**ARG-27 through ARG-31 · 2 January 2027 · All five experiments complete**

[Registered plan](protocol.md) · [Plan commit](https://github.com/flynn33/ASH-Model/commit/aba47675d9ab66823551532f486b6c693a1cd40d) · [All 300 pairs and meanings](projection/projection-pairs.csv) · [Native source and test drivers](../../../../tools/runic/language) · [Replay](#replay)

**An ASH state can be recovered exactly from its Adinkra vertex and four more bits.** The vertex tells us which states can be reached. The other four bits tell us which one we have. Two different drawings can still have that same state. A memory system needs a separate way to identify the source record.

![Fehu and Hagalaz share S036. Applying 0001 yields S277 and then 0010 yields S065, shared by Kenaz and Algiz. The vertex stays at 10.](example.svg)

Try the [two-step program](example.staff). Fehu and Hagalaz start at `000100100`. The first instruction gives `100010101`, an unnamed state with two saved examples. The second gives `001000001`, shared by Kenaz and Algiz. Both crossing rules agree. The top drawings are [register examples](../../register/v1/drawings.json). The lower lines are the actual notation read by the interpreter. Neither the initial nor the final word selects a unique drawing.

| Phase | Observation | Practical decision |
|---|---|---|
| [27](#arg-27) | The C++ reader executed every legal state and instruction combination. | Use the notation to exchange and inspect exact operations. |
| [28](#arg-28) | All 65,536 two-step cases reversed. The 81 depth-four paths had 16 endpoints. | Keep a trace whenever sequence matters. |
| [29](#arg-29) | Three full keys tied on accuracy, storage and lookup work. | There is no measured advantage to replacing an ordinary ordered key. |
| [30](#arg-30) | ASH-Net recovered 16 of 16 records after restart. Both AME recognizers returned complete sets but tied on every supported query. | Preserve provenance, context and record IDs. Resolve ambiguity explicitly. |
| [31](#arg-31) | All 256 valid states round-tripped. Dropping the four bits within a vertex merges 16 states. | Expose both fields in a debugger or visual editor. |

## Which of the original forms connect?

This supplementary inventory compares all 300 unordered pairs of the 24 corrected Elder Futhark forms and the additional swastika comparison sign. Every result was checked both ways against the [original translations](../../register/v1/occurrences.csv). A crossing either allows both lines to continue separately or joins them at the intersection. The lines stay intact in both readings.

| Reading | Same state, identity only | Different states linked by a message | Different vertices, no message | Total |
|---|---:|---:|---:|---:|
| Through | 7 | 13 | 280 | 300 |
| Joined | 6 | 12 | 282 | 300 |

**Eleven pairs have the same nonzero translation under both readings.** All links work in both directions. The table groups pairs sharing a message, with each combination between the two columns counted separately.

| Message | One side | Other side | Pairs |
|---|---|---|---:|
| `0011` | Fehu or Hagalaz | Kenaz or Algiz | 4 |
| `1011` | Uruz | Isa | 1 |
| `1110` | Thurisaz | Dagaz | 1 |
| `1110` | Ansuz | Gebo or Nauthiz | 2 |
| `0010` | Eihwaz | Tiwaz | 1 |
| `1101` | Eihwaz | Swastika | 1 |
| `1111` | Tiwaz | Swastika | 1 |

These eleven pairs reduce to **seven distinct transitions between state values**. For example, the four combinations on the first line all use the same two words. Meanings were carried through from the register for inspection. They played no part in computing any edge. The [pair table](projection/projection-pairs.csv) includes every failure, every identity and all glosses. Read `0000` as an existing collision, and `unreachable` as a different orbit.

**Othala is the only input that changes.** With separate crossings it shares a word with the comparison sign and reaches Eihwaz and Tiwaz by `1101` and `1111`. With joined crossings it reaches Wunjo by `1110`. Its vertex changes from 12 to 13. Mannaz stays at 11. Dagaz stays at 2 and Ingwaz at 8. Neither proposed pairing, Othala with Mannaz or Dagaz with Ingwaz, is an ASH translation under either convention. No longer chain of these instructions can cross that boundary.

The earlier mask `101010010` is even but flips station 8. Every row of the [canonical generator](../../../../src/ash_model/code.py) has zero there. The interpreter accepts this pattern as a state and rejects it as an operation. The 50 original control cases remain intact alongside all 800 ASH cases. Nothing here establishes an ancient meaning, a lost letter or historical novelty.

## ARG-27

### A complete instruction set for the 16 ASH translations

The [C++20 interpreter](../../../../tools/runic/language/staff.cpp) reads the [nine-contact notation](../ARG-26/operators.svg). A spine spans 11 units. Read from the one-unit margin toward the two-unit margin. At positions 1 through 9, a tooth ending on the spine gives 0 and one crossing it gives 1. The terminating teeth must lie on the same side. Reversing segment endpoints or presenting segments in a different order does not change the reading.

- The reader classified [all 512 words in both roles](execution/language-words.csv). It accepted 256 even starting states and 16 codeword instructions. It rejected all [20 negative controls](execution/language-summary.json) without emitting a result.
- All [4,096 native translations](execution/translations.csv) agreed with ASH. The trials changed scale, reflection, position, line order and endpoint order of the operation drawings together. A separate reader recovered every possible valid output from the C++ rendering.
- All [800 register traces](execution/register-traces.csv) matched. These use the measured words of the 25 corrected inputs under each rule, rendered as staffs. The projection trial independently recomputed those words from the unchanged coordinates. This is exact segment input. Handwriting, image recognition and arbitrary damaged drawings have not been tested.

## ARG-28

### Composition, inversion and bounded recursion

For a starting word $x$ and four-bit messages $a,b$, the endpoint is $x+(a+b)G$ over $\mathbb F_2$. Since each message is its own inverse, an inverse block reverses its instructions. A pair and its reverse have the same endpoint. Their intermediate states differ whenever $a\ne b$.

| Test | Result |
|---|---|
| [All ordered pairs](execution/pairs.csv) on all admissible words | 65,536 of 65,536 matched the combined message and returned home with the inverse. |
| Exchange the two instructions | 61,440 traces changed. No endpoint changed. |
| [Nested programs](execution/composition-summary.json) | Depths 1–16 matched literal expansion. The 65,536-step boundary succeeded. Oversize and empty groups failed. |
| [Ternary tree](execution/branches.csv) from zero | All 81 paths and their prefixes matched the repository branch rule. Each endpoint represented 2–7 paths. |

In the example, applying `0010` first passes through S368 instead of S277. Both orders arrive at S065. The single message `0011` also reaches S065. Knowing the endpoint cannot tell us which program ran. The interpreter supports finite repeated and inverse blocks. The test driver expands the [reference tree](../../../../src/ash_model/branching.py) outside the interpreter.

## ARG-29

### Can geometry serve as a memory address?

![Generated loop, fork and rail patterns, with query and absent counts](templates.svg)

The three constructed families deliberately have several possible backbones. [The evaluator](../../../../tools/runic/language/memory.py) enumerated contact patterns up to the symmetries of each template. It omitted every fifth pattern within each family, stored two versions of the remaining 95 and queried all 118 with transformed, reordered segments. Each rule had 190 records, 95 supported queries with two required IDs each and 23 absent queries. The two rules gave identical counts on the same fixtures.

| Lookup key | Exact sets out of 118 | Candidate inspections | Work units | Index bytes |
|---|---:|---:|---:|---:|
| Scan | 118 | 22,420 | 22,420 | 0 |
| First longest run | 41 | 1,598 | 1,716 | 510 |
| Ordered roles, family omitted | 118 | 410 | 528 | 894 |
| Family and low four bits | 118 | 996 | 1,114 | 478 |
| Family and orbit | 118 | 782 | 900 | 478 |
| Family and full ordered roles | 118 | 190 | 308 | 1,918 |
| Family and role staffs | 118 | 190 | 308 | 1,918 |
| Family, orbit and residual | 118 | 190 | 308 | 1,918 |

A work unit is one bucket lookup or one inspected candidate. All methods check the family and complete contact sequence after candidate selection. Storage counts 16-bit bucket offsets and record positions. Shared records, extraction, index construction and verification time are excluded. These are operation counts, with no claim about latency or throughput.

The first-run shortcut missed 154 IDs. It can select a different tied run when the input order changes. The full ASH key and the ordinary key partition the records identically. The compact orbit key beat the preselected four-bit control. In a **supplementary** comparison with all 70 choices of four role bits at 478 bytes, two ordinary choices used less work, two tied and 66 cost more. The best used 826 units. Choosing those positions after observing the data would require another sample to validate.

[Addresses](memory/addresses.csv) · [Record keys](memory/memory-keys.csv) · [All lookups](memory/memory-queries.csv) · [Summary](memory/memory-summary.json) · [Four-bit comparisons](memory/memory-supplementary.csv)

## ARG-30

### What survived an engine restart?

The probes used synthetic records in temporary directories on Linux, with Swift 6.0.3 and g++ 14.2.0. No user vaults, installed plugins or upstream sources were modified. The two components answer different questions.

**ASH-Net.** The [Swift probe](../../../../tools/runic/language/net/ASHNetProbe.swift) compiled against the [preprint revision](https://github.com/flynn33/ASH-Memory-Engine/tree/eef17dc023732c8897193345d1c3e89f56a3a21f/Sources/ASHPrototype). The [driver](../../../../tools/runic/language/net/replay.py) checked five source hashes and changed only `import Darwin` to `import Glibc` in a temporary Linux copy of VaultStore.swift. It used native Markdown vault storage, association, recall and packed-address resolution. Three isolated vaults each went through three processes. The fixture supplied a cue string derived from the word and a common context of 13. The engine received addresses and cue strings, never a drawing.

| Cue supplied for the same 16 records | Distinct cues | Hits with two independent sources | Hits after restart | Resolved by packed address, context and ID |
|---|---:|---:|---:|---:|
| Direct word | 16 | 16 | 16 | 16 |
| Word read back from a staff | 16 | 16 | 16 | 16 |
| Orbit representative | 2 | 0 | 0 | 16 |

Eight supported records shared each coarse cue. ASH-Net abstained on both. One source, a repeated source, an unseen cue and withdrawal of the second source all produced empty recall. The withdrawal survived a second restart. An unknown ID or wrong context failed to resolve. This tests synthetic learned associations, separate from the packed-address lookup. It does not test open-ended semantic recall.

[Packed addresses](engines/net-addresses.csv) · [Observations](engines/net-cases.csv) · [Revision and counts](engines/net-summary.json)

### What happened when AME recognized the addresses?

The [AME driver](../../../../tools/runic/language/ame/replay.py) compiled the unchanged [native plugin 2.4.6 C++ recognition module](https://github.com/flynn33/ASH-Memory-Engine/tree/0deebd82061947b55558c1fc186eedd633a9dd16/plugins) and [Apple Swift scorer](https://github.com/flynn33/ASH-Memory-Engine/blob/0deebd82061947b55558c1fc186eedd633a9dd16/Native/Apple/Sources/AMECore/RecognitionEngine.swift). The Swift probe used the scorer's threshold and sorted the accepted scores. The C++ probe called `Recognition::evaluate`. Both used `familyWord.roleWord.SessionEvent.#ID` with distinct record and query suffixes to avoid the raw string equality shortcut. All accepted hits scored 60 against a default threshold of 50.

| Per crossing rule | Exact result sets before verification | IDs returned | Extra IDs | Absent queries with hits |
|---|---:|---:|---:|---:|
| Direct full address | 118/118 | 190 | 0 | 0/23 |
| Full address read from staffs | 118/118 | 190 | 0 | 0/23 |
| Two orbit representatives | 23/118 | 782 | 592 | 18/23 |

**The right set can still be the wrong single answer.** Both implementations agreed on accepted scores, IDs and order in each direction. For all 95 supported full-address queries two records tied, and reversing candidate order changed the first result every time. The extra comparison of family and full contact sequence in the test harness removed all orbit-only false candidates. This verification step is external to AME. The results cover recognition and the ASH-Net storage path above. They do not establish end-to-end host behavior, production capacity or performance.

[Native cases and verified IDs](engines/ame-cases.csv) · [Revision and counts](engines/ame-summary.json)

## ARG-31

### What an Adinkra vertex actually stores

Let $p$ remove station 8. Let $r_v$ be the representative of the eight-bit quotient vertex $v$ containing $p(x)$. Insert the parity of $r_v$ at station 8 to make an even nine-bit anchor $a_v$. A valid word then has a unique four-bit residual $m$.

$$
x=a_v+mG,\qquad x+uG=a_v+(m+u)G.
$$

Every generator has zero at station 8, and the punctured code has rank four. Its 16 words are even, so each vertex has a single parity. The difference from the anchor identifies a unique message. Thus **a translation changes only the residual**. The vertex and residual use eight bits together, exactly the information in an even nine-bit word. A raw word of unrestricted parity additionally needs its actual eighth bit.

- [All words](projection/projection-words.csv) recovered exactly. Every one of the 8,192 raw translations preserved the vertex. The 4,096 admissible cases also matched geometric execution. Integer columns headed by `m` give the resulting nine-bit word in decimal.
- The [25 inputs](projection/projection-register.csv) occupy 12 vertices under either rule. They give 18 distinct valid words with separate crossings and 19 with joined crossings. These vertex numbers follow the repository Adinkra ordering. Other indexes may number orbit representatives differently.
- [Deleting each possible station](projection/projection-summary.json) recovered every even word using parity. **Only removing station 8** preserved a doubly even, distance-four code and a bipartite quotient. Every other deletion left eight odd masks and distance three.

### Signed loops

The [quotient](projection/projection-edges.csv) has 16 vertices and 64 signed, colored edges. All 112 two-color squares had sign product −1. All 240 nonidentity [ordered walks](projection/projection-walks.csv) closed. Swapping the first two colors reversed the sign in every one.

For example, at vertex 10 the mask for `0001` uses colors 1, 4, 5 and 8 in ascending order. The walk visits 10 → 4 → 12 → 11 → 10 with product −1. Swapping colors 1 and 4 gives +1. This is a change to the order of individual colored edges. Swapping whole ASH messages still preserves the endpoint. Individual edge steps are analytical, since flipping one bit alone fails ASH parity.

**Supplementary observation.** For each of the four generator loops, compare its sign at a vertex with its sign at zero in the same fixed order. These [four relative signs](projection/projection-vertices.csv) distinguished all 16 vertices. A bit is 1 where the signs differ. The four bits equal the four inner products of the vertex representative with the punctured generator rows. They do not distinguish words inside a vertex.

To see why, moving a color past a generator loop gives a minus sign for each different color it crosses. Each generator has even weight, so the net sign changes exactly when the moved color occurs in the generator. Following a representative from zero accumulates its inner product with that generator. The punctured code is self-dual, so the four checks have precisely that code as their common kernel. The [independent matrix tests](../../../../tests/runic/test_arg31.py) check the signs against the repository Garden matrices.

### Adding independent labels

We attached zero to three freely varying bits. The original action leaves them unchanged, and the parity test still covers only the first nine positions. The last column counts how many admissible states one displayed Adinkra vertex merges.

| Cube | Raw words restored with all labels | Raw translations | Cube edges | Valid words per displayed vertex |
|---|---:|---:|---:|---:|
| Q9 | 512 | 8,192 | 2,304 | 16 |
| Q10 | 1,024 | 16,384 | 5,120 | 32 |
| Q11 | 2,048 | 32,768 | 11,264 | 64 |
| Q12 | 4,096 | 65,536 | 24,576 | 128 |

All 7,680 words reconstructed with the required labels. The counts include Q9. This product construction demonstrates exactly what a fixed projection discards. It supplies no evidence about physical dimensions.

## Replay

Run from the ASH-Model repository root with its [locked test dependencies](../../../../requirements-test.lock). The normal Python tests check the saved evidence without external compilers. The independent native replay compiles the interpreter in a temporary directory and compares the regenerated files byte for byte. It prints which upstream trials ran.

~~~sh
export PYTHONPATH="$PWD/src"
python3.12 -m pytest tests/runic/test_arg27_28.py tests/runic/test_arg29.py tests/runic/test_arg30.py tests/runic/test_arg31.py
python3.12 -m tools.runic.language.check --check
~~~

For full replay, supply two source roots at the revisions linked above. The only required upstream files are the five under `Sources/ASHPrototype` listed in [net-summary.json](engines/net-summary.json) and the three paths recorded in [ame-summary.json](engines/ame-summary.json). The wildcard in the C++ paths selects the upstream plugin folder containing the 2.4.6 recognition module. The driver requires a unique match and checks both files by digest. Preserve their relative paths and LF bytes. Set `ASH_NET_ROOT` and `AME_ROOT` to the respective roots. Have g++ with C++20 support and Swift 6 on PATH.

~~~sh
python3.12 -m tools.runic.language.check --check --ash-net "$ASH_NET_ROOT" --ame "$AME_ROOT"
~~~

The [study manifest](manifest.json) covers the tested inputs, source, diagrams, tests and output tables. Unavailable source roots can be omitted individually for a partial check. In that case saved engine file hashes are checked, and that component is explicitly reported as unexecuted.

### Run the example directly

~~~sh
study=docs/ash-runic-geometry/studies/ARG-27-31
work=$(mktemp -d)
g++ -std=c++20 -O2 tools/runic/language/staff.cpp -o "$work/staff"
"$work/staff" --trace < "$study/example.staff"
"$work/staff" < "$study/example.staff" | "$work/staff" --trace
~~~

The first trace is `000100100 0001>100010101 0010>001000001`. The second reads back `001000001` from the emitted drawing.

A program begins with `state` and one drawing, followed by zero or more instructions, then `finish`. Each drawing is ten segments, each with four whitespace-separated integer coordinates `x1 y1 x2 y2` between −1,000,000 and 1,000,000 inclusive. A unit is one eleventh of the spine. Every tooth extends one unit from the spine on each occupied side. The following forms may be nested to depth 16 with at most 65,536 expanded steps.

| Form | Effect |
|---|---|
| `apply` followed by a drawing | Decode a codeword and translate the current state. |
| `repeat N` followed by a nonempty block and `end` | Repeat the block a positive integer number of times. |
| `inverse` followed by a nonempty block and `end` | Reverse the expanded instructions. |

Use `--state 000100100` or `--apply 0001` to emit a program fragment. With no options, the interpreter returns an executable drawing. With `--batch` it reads one whole program per line and returns one trace or an error per program. A malformed single program exits with an error before emitting any state.

## Implementation decision

Keep the C++ reader and reversible address split as research tools. In any future ASH memory adapter, keep the full word or its equivalent pair of fields, the original record ID, the context and the source evidence. Keep a trace if history matters. Before considering a production index, compare total build time, query latency, storage and tie resolution on an independent workload that includes ambiguous and absent queries. The [four deferred research directions](../../ROADMAP.md#saved-for-later) remain recorded separately.
