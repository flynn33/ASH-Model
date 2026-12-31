# Finite mathematics of ASH Runic Geometry

[Research plan](README.md) · [Roadmap](ROADMAP.md) · [Test vectors](baseline.json)

## 1. States, encodings and transformations

Use the [canonical implementation](../../src/ash_model/code.py) and [coordinate convention](../canonical-computational-specification.md). A displayed word reads left to right from 1 to 9. Coordinate 1 is the most significant bit. All vector addition below is over the field $\mathbb F_2$.

$$
V=\mathbb F_2^9,\qquad
E=\left\{x\in V:\sum_{i=1}^{9} x_i=0\right\}.
$$

The single nonzero parity constraint leaves $2^8=256$ admissible states among $2^9=512$. For a future glyph $g$, a candidate feature map $b(g)$ returns eight bits or an explicit failure. For a successful mapping define

$$
\phi(g)=\left(b_1,\ldots,b_8,\ \bigoplus_{i=1}^8 b_i\right).
$$

This separates the drawing, its measured features and its integrity bit. An odd number of visible strokes does not imply an invalid state. A scheme with nine independent strokes would have a different domain. No correspondence between features and strokes is fixed in this release.

For a row message $u\in\mathbb F_2^4$ the permitted translation is $c=uG$, with

$$
G=\begin{pmatrix}
1&1&1&1&0&0&0&0&0\\
1&1&0&0&1&1&0&0&0\\
1&0&1&0&1&0&1&0&0\\
1&0&0&1&1&0&0&0&1
\end{pmatrix}.
$$

The sixteen messages give sixteen distinct words. Their weight enumerator is $1+14z^4+z^8$. Consequently $C=\operatorname{rowspan}(G)$ is a doubly even $[9,4,4]$ code contained in $E$. All masks have $c_8=0$. The fourth row changes coordinate 9. Thus $x_8$ is constant within an orbit and $x_9$ follows parity. Neither coordinate has an intrinsic symbolic meaning.

## 2. What counts as a relation?

A code orbit is the set $x+C$. Each contains 16 states because $x+c=x+d$ implies $c=d$. There are 32 orbits in $V$ and 16 in $E$. For the parity-check matrix $H$ in [code.py](../../src/ash_model/code.py),

$$
x+C=y+C\quad\Longleftrightarrow\quad x+y\in C
\quad\Longleftrightarrow\quad Hx^\top=Hy^\top.
$$

Use the smallest integer in the orbit as its reproducible representative. Distinct glyphs at the same state are encoding collisions. Distinct states in one orbit have a unique nonzero translation. Hamming distance four alone leaves 126 possible differences, only 14 of which are codewords.

For a real-valued observable $f$, the projection

$$
(Tf)(x)=\frac{1}{16}\sum_{c\in C}f(x+c)
$$

is constant on each orbit, since shifting the summation by a codeword permutes $C$. Applying it again leaves the average unchanged. Equality of one observable does not establish orbit equality.

### Worked controls

| Input | Target | Difference | Orbit representatives | Verdict |
|---|---|---|---|---|
| `000110110` | `101100100` | `101010010` | `000101011` and `000101101` | Different orbits |
| `000110110` | `101100010` | `101010100` | Both `000101011` | Same orbit via row 3 |

The first row tests the provisional Othala–Mannaz claim. The observable $f(x)=x_8$ separates the two states even after averaging. In the second row the target is a synthetic control. Swapping features 7 and 8 globally would turn the first example into the second, a change in the encoding rather than a translation in the original system.

## 3. The Fano plane inside the code

Let $P=\{1,\ldots,7\}$. For each weight-four word with $c_9=1$, intersect its support with $P$. The remaining three coordinates form one line. For each such word, adding `111111101` gives its complementary weight-four word with $c_9=0$.

| Line | Mask including parity | Complement in $P$ | Complement mask |
|---|---|---|---|
| 1, 2, 7 | `110000101` | 3, 4, 5, 6 | `001111000` |
| 1, 3, 6 | `101001001` | 2, 4, 5, 7 | `010110100` |
| 1, 4, 5 | `100110001` | 2, 3, 6, 7 | `011001100` |
| 2, 3, 5 | `011010001` | 1, 4, 6, 7 | `100101100` |
| 2, 4, 6 | `010101001` | 1, 3, 5, 7 | `101010100` |
| 3, 4, 7 | `001100101` | 1, 2, 5, 6 | `110011000` |
| 5, 6, 7 | `000011101` | 1, 2, 3, 4 | `111100000` |

Each triple contributes three pairs. If two different lines shared two points, their masks would differ in just two positions, contradicting minimum distance four. The seven triples therefore cover all 21 pairs exactly once. This is the [Fano plane](https://mathworld.wolfram.com/FanoPlane.html), the Steiner triple system on seven points. Its incidence belongs to the code and exists before any glyph is measured.

**A useful prediction.** Given two distinct mutable features, exactly one triple contains both. For example, choosing 1 and 3 forces 6 *if* the move is a weight-four translation with $c_9=1$. Allowing $c_9=0$ also admits the complements 1, 3, 5, 7 and 1, 2, 3, 4. Two specified toggles alone do not force a particular shape.

## 4. A quantitative control for the glyph study

With coordinates 8 and 9 fixed, permute the first seven labels globally. Enumeration gives $7!=5040$ permutations, 30 distinct line sets, each appearing 168 times. The lines determine their complements and hence the whole code. For a statistic depending only on orbit membership, counting 5,040 rearrangements as independent observations would overstate the evidence.

For two distinct admissible states with equal eighth coordinate, let $k$ be the number of differing features in positions 1–7. The final bit is determined by $k$ modulo two. Under uniform relabeling the difference support is uniform among the $k$-subsets.

| Condition | Fraction of relabelings that put the pair in one orbit |
|---|---:|
| Different eighth coordinates | 0 |
| Same eighth coordinate, $k=3$ or $4$ | $7/35=1/5$ |
| Same eighth coordinate, $k=7$ | 1 |
| Same eighth coordinate, $k=1,2,5,6$ | 0 |

For $k=0$ and equal eighth coordinates the states coincide. Track these separately. Only $k=3,4$ can distinguish labelings in the proposed pair count. The pairs share features, so use a single global permutation per comparison. The exact upper-tail fraction includes the original labeling and all ties. Its smallest possible nonzero value for this design is $1/30$.

## 5. Composition and recovery

Addition cancels common features. Union retains them. If the features describe occupied segments, combine the eight payload bits using the declared operation, then recompute parity. For addition, linearity gives the same result as adding the complete states. For union, a bitwise OR of the full states can violate parity. A union of measured features may also differ from measuring a physical overlay.

The strict decoder accepts $r$ only if $\min_{c\in C}d_H(r,c)\leq1$. The [state table](../../data/ash-state-reference.csv) gives the following exhaustive counts.

| Class | Distance 0 | Distance 1 | Distance 2 | Distance 3 |
|---|---:|---:|---:|---:|
| Even | 16 | 0 | 240 | 0 |
| Odd | 0 | 144 | 0 | 112 |

For a known orbit anchor $a$, decode $r+a$ and restore $a$ only on success. A damaged drawing can alter several measured features. Recomputing parity after a single payload change itself changes a second bit relative to the original state. Test physical damage, feature extraction and errors in stored bits separately.

## Sources and scope

- James Daley, [ASH Model v1.1.0, sections 2–6](https://ashcosmology.net/wp-content/uploads/2026/09/ASH-Model-Preprint-v1.1.0.pdf). State space, generator, recovery and projection.
- [Codeword table](../../data/codewords.csv) and [state reference](../../data/ash-state-reference.csv) from the [starting revision](https://github.com/flynn33/ASH-Model/commit/627c05df4297215162f5c0383d450b1966ed7bd5).
- [Local checks](verify_baseline.py) reproduce the finite counts and controls. Historical interpretation and the measurement map remain open.
