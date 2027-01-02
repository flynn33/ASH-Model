# ARG-16 · Identification across inscriptions

[Roadmap](../ROADMAP.md#next-research-phases) · [Shared review rules](README.md#follow-up-studies)

**Open · Requires the ARG-01 release and separately allocated evidence.** Can a corrected form from a new source be distinguished from similar alternatives by reference to a different inscription?

## 1. Audit identity before geometry

Reconcile the existing [two-score comparisons](../studies/ARG-01/bounds.md) with [catalogue identities](../studies/ARG-01/identities.csv). Keep the original results intact. These are dependent development comparisons of submitted segments.

| Kylver and Grumpan position | Catalogue identities | Separated | Unresolved | Use |
|---|---|---:|---:|---|
| 07 | EF-G and EF-G | 4 | 12 | Same identity |
| 17 | EF-T and EF-T | 6 | 2 | Same identity |
| 24 | EF-O and EF-D | 0 | 8 | Different identities |

All Grumpan readings in this comparison carry uncertainty flags. A reversal of row order, a variant or a damaged slot requires a documented decision. Never align rows by position alone.

## 2. Reserve independent families

The curator records identities, variants, provenance and inclusion decisions in `families.csv`. Keep derivatives and shared dies together. Exclude reference-family copies from the targets. Use independent, reviewed corrected coordinates. Preserve the original units, endpoint disks and contact alternatives.

Group references by run count and junction count before opening targets. Use one common candidate panel per group with one reference per identity. Hide the correct match and commit the distances and margin bounds for every candidate under opaque IDs before releasing the key.

## 3. Freeze the decision

For the main comparison use Euclidean distance on $(D,H,R)$, with each coordinate divided by a positive scale fixed from development evidence. Publish the scale rule, zero-spread handling, candidate sets and eligibility in `protocol.md`. Require an available reference for the target identity and at least one matched alternative. Register any ordered-junction comparison separately before disclosure.

For target $x$, own reference $a$ and alternatives $b$, calculate the margin

$$
m=\min_{b} d(x,b)-d(x,a).
$$

Bound the margin jointly over all admitted target and reference placements and graphs. Use the same target placement in every term. A certified lower bound above zero is a robust win. An upper bound below zero is a robust miss. Record proven ties, unresolved signs, exclusions and missing references separately. Exact equality of scores and relative identification answer different questions.

## 4. Compare and quantify

Report robust wins divided by all eligible targets within each family, including ties and unresolved cases in the denominator. Give families equal weight and report coverage against all scheduled targets. Permute target identity labels within each registered group, moving all uses of an identity together and holding references fixed. Publish exchangeability assumptions and attainable resolution. An empty denominator or insufficient independent information leaves the comparison inconclusive.

## 5. Review

Publish `candidates.csv`, blinded `distances.json`, the dated key release and `margins.csv`. Test an identity swap at position 24 and a duplicate die across splits. Both must trigger review. Report evidence for discrimination only if the registered effect and uncertainty criteria hold at the required coverage. Otherwise report the estimate and its limits. A miss does not establish a historical copying error.
