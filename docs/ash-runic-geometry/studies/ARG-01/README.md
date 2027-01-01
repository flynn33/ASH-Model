# ARG-01 · Elder Futhark source catalogue

[Roadmap](../../ROADMAP.md) · [Phase plan](../../plans/ARG-01.md) · [Transcription pilot](transcription.md)

**2027-01-01 · Stage 1 complete · Stage 2 in progress**

The first inventory covers 24 identities in four published rows. Each identity has at least one unmarked catalogue reading. **No stroke geometry has been accepted.** The 96 positions include damage, unidentified marks and editorial reconstructions. They cannot be treated as 96 independent samples.

## What the records support

| Runor record | Museum accession | Family | Evidence within the selected row |
|---|---|---|---|
| [Kylver, G 88](https://runor.raa.se/inscription?id=53ac3471-3e35-458f-bf39-ca2935481d61) | SHM 13436 | STONE-G88 | 21 unmarked readings and 3 damaged readings on surface A |
| [Grumpan, Vg 207](https://runor.raa.se/inscription?id=d5024f02-c8b4-4168-b02c-ad97c5559b42) | SHM 14392 | DIE-260 | 19 unmarked, 3 damaged and 2 unidentified |
| [Vadstena, Ög 178](https://runor.raa.se/inscription?id=f841de88-eea8-4b0d-9b58-99cfd0c66a56) | SHM 70 | DIE-377 | 24 positions from older documentation of a lost object |
| [Mariedamm, Nä 10](https://runor.raa.se/inscription?id=c976fb7f-d9c7-4526-9850-a8e0b4d3e599) | SHM 12762 | DIE-377 | 24 positions in the row reconstructed from Vadstena |

Mariedamm and Vadstena share a die. Runor also reconstructs the text of Nä 10 from Ög 178. Keep the two impressions together in all later splits. Individual surviving marks on Mariedamm need their own image evidence. See also [Östergötlands runinskrifter, p. 172, 178 b](https://www.raa.se/runinskrifter/sri_ostergotland_b02_h02_text.pdf#page=76). The three families are provisional provenance groups. Statistical independence remains untested.

### Reconstruct the inventory

1. Start with [sources.csv](sources.csv). Each row identifies one object, surface or impression, and SRDB record accessed through Runor. The date fields are catalogue estimates in CE. Read them with `date_note`, especially Grumpan's approximate year. The source links identify the records used. No object imagery is distributed here.
2. Read only the alphabetic row described by `scope`. Remove separators and preambles. For Kylver exclude the trailing indeterminate sign and the other surface. Keep the edition's order and uncertainty marks. The [Swedish National Heritage Board conventions](https://www.raa.se/hitta-information/runor/begrepp-och-principer-for-translitterering/) explain the notation.
3. Join [identities.csv](identities.csv) on `source_id`. The one-based position identifies a slot in this excerpt. The `form_id` identifies that candidate form and `identity_id` aligns it across objects. Kylver has p then ï at 13–14 and d then o at 23–24. Grumpan has ï then (p) and (o) then d. Sorting all rows into one ideal order would erase these differences.
4. Retain the token and the evidential status separately. For direct catalogue text, plain letters are `listed` (40), parenthesized letters are `damaged` (6) and dashes are `unassigned` (2). At Grumpan 15–16 the normalized text supplies z and s as alignment labels only. Whole-row evidence takes precedence over individual letters for `older_record` (24) and `reconstructed` (24). All geometry is `unmeasured`.

## Verification from the repository root

```sh
python3.12 tools/runic/arg01.py --check-digests
python3.12 -m pytest -q tests/runic/test_arg01.py
python3.12 docs/ash-runic-geometry/verify_baseline.py
python3.12 -m pytest -q tests/test_local_verification.py::test_rebuilt_proof_matches_committed_certificate
```

The [checksums](catalogue.sha256) pin the two local tables. The [validator](../../../../tools/runic/arg01.py) checks their internal agreement. It cannot verify the catalogue against the original objects. The [pilot register](readings.json) identifies candidates only. The next evidence required is a registered image and two independently recorded tracings per case. Geometry, contextual evidence, family allocation and release review remain open.
