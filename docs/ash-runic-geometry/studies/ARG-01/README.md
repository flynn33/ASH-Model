# ARG-01 · Elder Futhark source catalogue

[Roadmap](../../ROADMAP.md) · [Phase plan](../../plans/ARG-01.md) · [Transcription pilot](transcription.md)

**2027-01-02 · Stage 1 complete · Further catalogue work deferred**

This page preserves the earlier study. The [current roadmap](../../ROADMAP.md#next-research-phases) uses existing corrected geometry and has no catalogue prerequisite.

[Length and diameter](length.md) · [Junction review](junction-review.md) · [Context and negative controls](source-review.md) · [Compare eight Kylver positions](positions.md) · [Compare scores under endpoint uncertainty](bounds.md) · [Test rotation, reflection and subdivision](invariance.md) · [Check endpoint and contact sensitivity](sensitivity.md) · [Scale the corrected geometry directly](scaling.md) · [Two blind machine readings and the scale test](machine.md) · [Drawing, museum photograph and RuneS observations](history.md)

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
python3.12 tools/runic/arg01.py --correction
python3.12 tools/runic/arg01.py --check-digests
python3.12 -m pytest -q tests/runic/test_arg01.py
python3.12 docs/ash-runic-geometry/verify_baseline.py
python3.12 -m pytest -q tests/test_local_verification.py::test_rebuilt_proof_matches_committed_certificate
```

The [checksums](catalogue.sha256) pin the two local tables. The [validator](../../../../tools/runic/arg01.py) checks their internal agreement. It cannot verify the catalogue against the original objects.

## Corrected geometry

Preserve the observed endpoints of each supported run. Join those endpoints with a straight segment. The [Kylver worked example](correction.md) compares six ways to locate a continuous part of the upright in G88-A-11. It demonstrates a correction on a photograph. The two machine readings differ on the upper limit and a possible bend.

### Straight-segment model

Each segment is determined by two distinct endpoints. Its points are $P(t)=(1-t)A+tB$ for $0 \le t \le 1$. A bend requires an explicit shared vertex. A crossing can have a known position and uncertain connectivity. The [protocol](transcription.md#straight-segment-rule) requires evidence for each endpoint and retains gaps separately.

![Three illustrative constructions for I, G and F with marked endpoints](segments.svg)

These [integer-grid constructions](constructions.json) illustrate the segment notation. Their proportions are design choices and they have no measured source endpoints. The arms of F are hypothetical here. They cannot supply missing strokes on Kylver. The examples use y up, while photograph coordinates use y down. Keep these examples out of reader packets, the observed atlas and all confirmatory analyses.

## Kylver pilot registration

The [Swedish History Museum record 267753_HST](https://samlingar.shm.se/object/B41A7D55-F30E-4706-92AD-CFD16596ADA6) agrees with Runor on G 88, accession 13436 and the selected alphabetic row. Its date range of 400–550 CE differs from the bounds in the Runor record. Preserve both estimates. The museum's dimensions describe the slab. The photograph shows only part of it, so the physical scale is unknown.

The [register](readings.json) fixes the [Gunnar Creutz photograph](https://commons.wikimedia.org/wiki/File:Kylverstenens_futhark-inskrift_1384-1385.jpg), original JPEG digest, EXIF orientation, decoded RGB digest, crop bounds and crop digests. The photograph and unscaled PNG extracts remain under [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/). The [published numeric input](G88-A-11-rgb-sums.csv) contains the per-pixel RGB channel sums of the upright crop under the same license. [Replay the Python calculation](correction.md#reproduce-the-calculation) without the reader package.

The photograph shows dark bands against the stone. EXIF lists editing software, but identifies no particular edit to the inscription. Infill, retouching, stitching and the boundary between color and incision are unresolved. The pilot measures visible marks in the image plane only. A physical groove claim requires a suitable additional view or surface measurement.

| Form | Left, top | Width × height in pixels | Question |
|---|---|---|---|
| G88-A-11 | 765, 64 | 43 × 224 | Can both ends be localized? |
| G88-A-01 | 65, 72 | 111 × 224 | Which portions have readable support? |
| G88-A-07 | 478, 64 | 82 × 224 | Can the contact be classified? |

Positions follow the catalogue row from the left of the photograph. Bounds include the left and top edges and exclude the right and bottom edges. A rectangle locates the candidate. It gives no endpoint estimate.

### Replay the issued crops

From the checkout root, use the extracted curator directory as the argument below. It contains the downloaded JPEG, its full RGB decode (`raster.png`) and three unscaled PNGs. The verifier checks the registered byte and pixel digests, compares every crop to its specified region and recomputes the six upright measurements.

```sh
python3.12 tools/runic/arg01.py --check-digests --verify-pilot /path/to/curator
```

The raster was decoded with macOS sips-316 using `-s format png`. Each extract used `-c height width --cropOffset top left` on that raster. JPEG decoders can differ slightly, so the supplied raster fixes the comparison pixels. The geometry tests also replay all 52,864 pixel centers without the photographs.

**Grumpan screen.** The [historical contact review and cross-inscription comparison](comparison.md) adds two machine readings of four Grumpan crops and a separate comparison of the printed rows. STONE-G88 and DIE-260 are reserved for development. The [second photograph and Arlon source review](second-view.md) adds eight readings of a separate exposure of Grumpan. A disputed junction remains outstanding.

**Kylver review open.** The [first pair](machine.md) and [two follow-up pairs](reconciliation.md) supplied 28 readings across 11 crops. The [development atlas](atlas.json) preserves the follow-up cases and references the first pair by digest. Preserve the private receipts and curator keys. No form is approved for ASH classification.
