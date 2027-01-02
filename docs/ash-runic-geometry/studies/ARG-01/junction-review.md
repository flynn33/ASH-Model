# ARG-01 historical junction review

**Decision on 2027-01-02.** Keep the [pilot](transcription.md#reconciliation-and-export) open. Across 52 saved machine readings, no reader chose crossing alone at any contact. Consequently no matching of paths in these readings can produce the [required disagreement](comparison.md#what-is-actually-disputed). The targeted literature review below identifies further locations worth checking. It establishes no opposed pair.

## Replay of recorded decisions

The [screen](../../../../tools/runic/junction_review.py) reads the five public submission files used for corrected straight segments. It validates segment references and alternatives, then takes each declared contact once, including a contact involving more than two segments. The [results](junction-review.json) give input hashes and per-reader counts. Multiple readings, contacts and views of one object remain dependent.

| Reading group | Readings | Crossing only | Junction only | Both retained |
|---|---:|---:|---:|---:|
| Kylver A–F | 28 | 0 | 63 | 29 |
| Grumpan G–H | 8 | 0 | 13 | 0 |
| Printed rows I–J | 8 | 0 | 10 | 7 |
| Grumpan K–L | 8 | 0 | 7 | 6 |
| Total | 52 | 0 | 93 | 42 |

A crossing leaves paths unconnected. A junction connects them. Retaining both allows either reading. An omitted path, a gap or an intersection computed after scaling cannot supply an exclusive decision.

For the same form and crop digest, the screen lists all opposed combinations from distinct readers. A listed pair would require manual review. Contact numbers are one-based indices local to a submission. The curator must match the same visible paths in the original frame and verify the independent locks. The screen does not align different views or certify historical evidence. The absence of any crossing-only label also rules out opposition across the saved views.

```sh
python3 -m tools.runic.junction_review --check
python3 -m pytest -q tests/runic/test_junction_review.py tests/runic/test_contact_graph.py
```

## Source checks

This was a targeted review of published descriptions of crossing, binding, damage and contact vocabulary. It adds no measurements, images or study families.

### Stetten, grave 133

[Pieper, *Nytt om runer* 5, pp. 6–7](https://www.arild-hauge.com/Nytt_om_Runer/Nytt%20om%20Runer%20vol%205.pdf#page=7) identifies a specific intersection in the sketch and text on p. 7, inventory STE 133/21. The lower branch of an isolated *f* crosses the adjacent *me* binding. Pieper infers the *f* was cut later. Two faint branches at the right stave of *d* are a separate feature. The proposed carving order alone cannot determine connectivity.

[Looijenga, chapter I, note 13](https://research.rug.nl/files/3230050/c1.pdf#page=13) examined the piece and questioned whether the marks amid the scratches are runic. That concerns identification of the inscription. It supplies no alternative junction decision at the lower branch. [RuneS find 203](https://www.runesdb.de/en/find/203) links SG-112 to Ste 133-21 in Freiburg. Its [interpretations](https://www.runesdb.de/find/203/interpretations) do not settle this contact. For follow-up, seek an independently documented tracing that distinguishes this branch from the surrounding scratches and identifies the particular element of *me* it encounters.

### Hole 2, side A

[Solheim et al., fig. 8, sequences 3–4](https://www.cambridge.org/core/journals/antiquity/article/inscribed-sandstone-fragments-of-hole-norway-radiocarbon-dates-provide-insight-into-runestone-traditions/52AF86395C4454EF01F436465EC5DE22) report a particularly relevant ambiguity on the left middle of the slab. In the upper row, diagonals across the right of *m* may be accidental or part of an *ma* ligature. These are alternatives offered in one account. An accidental stroke could be omitted entirely and a ligature reading leaves the graph unspecified. The nearby grid and the triangle by a possible *m* in sequence 2 are separate features.

For a targeted follow-up, use [Zilmer and Vasshus, §4.1.3](https://doi.org/10.1075/nowele.00080.zil) and the [model linked from the 2025 report](https://3d.unimus.no/data/64d1dc4f-35da-470e-b47f-8c2db355fcb2/) to locate each diagonal separately. Only the 2023 article outline was accessible here. No geometry was extracted from the model.

### How to locate a contact in RuneS

[Zimmermann and Zimmermann, *Studien zur runischen Graphematik*, figs. 12–13](https://uu.diva-portal.org/smash/get/diva2%3A1722538/FULLTEXT01.pdf#page=44) illustrate two ways elements can meet. Garbølle KJ 30, sign 9, contact 1 has stave 1 touching branch 2. Kalleby Bo KJ 61, sign 8 in the figure, contact 1 has stave 1 overlapping hook 1. The examples belong to different objects. Preserve the sequence and element IDs with the figure reference. In the [Kalleby transcription](https://www.runesdb.de/find/64/inscription), a sign number alone can be ambiguous across sequences. Physical overlap by itself leaves the graph decision open.

### Other checks

- **Arlon, grave XVII.** [Colling and Zeippen, p. 107, n. 36](https://www.academia.edu/1357475/La_place_du_mobilier_du_Vieux_Cimeti%C3%A8re_dans_la_section_m%C3%A9rovingienne_du_Mus%C3%A9e_Arch%C3%A9ologique_dArlon) supply museum identifier **ME/P 053** for the silver capsule. The target is the diagonal on the inscribed side, distinct from the face cross. [Findell, vol. II, p. 8](https://eprints.nottingham.ac.uk/11233/2/MFindell_thesis_vol2.pdf#page=20) reports a possible binding versus an incidental line. The [excavation catalogue](https://oar.onroerenderfgoed.be/item/5558) did not yield inspectable figures here. The [earlier review](second-view.md) still needs the original Arntz and Zeiss p. 435 and Krause p. 286 for any explicit decision about connectivity.
- **Pforzen.** [Nedoma, pp. 99–100](https://an.univie.ac.at/publ/publ3021.pdf#page=2) distinguishes line I signs 5–6 from 10–11. At 10 keep the lower shared branch separate from the upper one extending across the next stave. Combining those observations changes the target.
- **Broholm/Oure.** [Nowak, IK 34, sign 10](https://arild-hauge.com/PDF/brakteatenes%20innskrifter_SeanNowak.pdf#page=141) relays Düwel’s description of opposed *u* shapes crossing to resemble *d*. This is one explanation of the shape. [RuneS find 217](https://www.runesdb.de/find/217) groups two impressions from the same die. Neither the two shapes nor the two impressions furnish independent opposing decisions.

A future candidate needs a registered source, a stable location and independently supported paths. Preserve the two blind submissions and their uncertainties before reconciliation. Repeated scaling of one corrected drawing cannot add a reader. None of these leads advances the pilot to atlas acceptance.
