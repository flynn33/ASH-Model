# ASH Runic Register v1

**2 January 2027 · Exploratory comparison · 24 Elder Futhark forms and one additional sign**

[Illustrated register](ASH-Runic-Register-v1.pdf) · [Fieldbook by input](ASH-25-Fieldbook.pdf) · [All results](occurrences.csv) · [Open states](open-states.csv) · [Complete archive](ASH-Runic-Archive-v1.zip)

Four of the 173 states without a name under either crossing rule have example drawings that share a layout with a published sign. The other **169** have no layout match in the selected 94 chart entries. No constructed example matches a reference template in exact proportions after alignment and uniform scaling. The comparison measures resemblance. It cannot establish historical priority, transmission or the existence of a lost letter.

![Saved examples and independent straight-line readings of the four comparison layouts](ASH-First-Comparisons.png)

## Following a result

For example, Laguz in column 13 leads to **S072** under both rules. The two example drawings use different crossbar heights. Their shared layout occurs in the Younger Futhark short-twig h and the Kensington e. A layout alone does not determine a sound, name or date.

| State | Inputs and column | Upright parallels |
|---|---|---|
| S012 | Perthro or Ehwaz, 13 | Long-branch o |
| S017 | Perthro or Ehwaz, 02 | Long-branch t, Anglo-Frisian Tir and Spirit Pond t |
| S033 | Jera or Sowilo, 03 | Younger Futhark k, Spirit Pond k and Hassela n |
| S072 | Laguz, 13 | Short-twig h or m, medieval e and Kensington e |

The [reference index](case-index.csv) includes negative comparisons. The ticked X and the crossed staff with a sloping top from the Kensington and Spirit Pond discussions had no parallel in the saved drawings. Källström documents [Swedish variants](https://www.raa.se/in-english/kensington-runes-in-halsingland/) and [nineteenth-century evidence](https://www.diva-portal.org/smash/get/diva2%3A1847943/FULLTEXT01.pdf#page=113). [Haugen's analysis of Spirit Pond](https://www.journals.uc.edu/index.php/vl/article/download/5158/4022/6835#page=18) discusses its dependence on Kensington. These claims cannot serve as independent confirmations.

## Scope and counting rules

This register uses the full [chart](https://www.shieldmaidenssanctum.com/blog/2019/3/12/the-elder-futhark-runes-and-their-meanings) and a separate standardized hooked cross. Both mirror readings of that sign encode identically. Its inclusion is a comparison with a [symbol beside a runic inscription](https://names.ku.dk/selectednames/salloev-carved-in-stone/). The eight fixed positions and results of [ARG-21 through ARG-25](../../studies/findings.md) remain a separate study. The register uses the same [eight predicates](../../studies/ARG-24/feature-map.json) on different drawings.

- [850 occurrences](occurrences.csv) preserve every route. Each of the two crossing rules gives 25 unchanged cases and 375 changes. The 50 original-mask cases use 101010010, which changes invariant bit 8 and falls outside the ASH code.
- [196 state records](states.csv) include 192 ASH values and four additional control-only values. The same 192 values were reachable in the 24-input run. Adding the sign introduced new routes. S078 has a name only under the joined rule.
- A state identifies nine bits. A drawing identifies one realization of that state. The [coordinates](drawings.json) preserve both A and B when the fieldbook offers two examples. The original pair test included redundant points on straight segments. [Three corrections](repeated-geometry.csv) retain the original records. S033 and S085 each repeat one upright shape, and S192 repeats after a half-turn.
- The 173 consistently unnamed states contain 346 example records, 344 distinct upright geometries and 337 distinct upright geometries without a layout parallel. An open state is a lead within this sample. It carries no claim of worldwide novelty.

The [comparison rows](comparisons.csv), [templates](references.json) and [sources](sources.json) record both orientation and provenance. The sample was selected after seeing the results. It includes shared forms and related sources. A useful next check would freeze new reference drawings and a complexity-matched control set before measuring overlap.

## Verification and reuse

From the repository root, run the following with the repository test dependencies.

~~~sh
python3.12 docs/ash-runic-geometry/verify_baseline.py
python3.12 -m pytest tests/runic/test_register_v1.py
~~~

The tests check the archive digest and the exposed files, reconstruct both input graphs with exact coordinates, and compare the recorded translations with the repository implementation. The Git copies of the CSV files use LF line endings. The ZIP retains the original bytes and both earlier experiments.

For a full research replay, extract the archive in a new temporary directory and follow the included README. Keep any populated worldwide comparison log outside the replay folder. The archived findings script recreates the blank template on each run. Keep new comparisons in a separate version keyed by drawing and event ID.
