# ARG-01 · Independent transcription pilot

[Catalogue](README.md) · [Curator register](readings.json) · [Phase plan](../../plans/ARG-01.md)

**Protocol ARG-01-pilot-2 · 2027-01-01**
The pilot tests whether two readers can recover the same geometry from a documented image. Every crop from the Kylver slab belongs to development family `STONE-G88`. No member of that family may later serve as independent replication or prediction evidence.

## Curator preparation

1. Screen the [Creutz photograph](https://commons.wikimedia.org/wiki/File:Kylverstenens_futhark-inskrift_1384-1385.jpg) against the object and surface in the catalogue. Register the original file revision, download date, byte digest, image dimensions, orientation metadata, attribution and reuse terms before cropping. Preserve the original. Record any known infill, painted outline, retouching, stitching, glare or obscured surface. If the image shows only a modern outline, seek another view or exclude it from incision measurements.
2. Locate the three candidates in the register. An unmarked catalogue reading cannot establish intactness. Confirm the position on the full image and save its bounding rectangle and uncertainty. If placement is ambiguous, keep the alternatives and exclude that candidate from the primary pilot. Log substitutions and reasons before readers see the images. Use the same family where possible.
3. Give each reader the same unannotated, full-resolution crops, with opaque IDs in separately randomized order. Keep the key, catalogue, candidate categories, glosses, feature map and other readings out of the reader packet. Record any prior exposure. Neither reader may use a font, a reconstruction or an expected code state to complete a mark. Each submits a dated, immutable record before comparing results.

## Reader instructions

- Report the crop ID, image digest, reader ID, tool version, magnification, coordinate precision and any display adjustment. Preserve the supplied orientation. If a physical scale or direction cannot be inferred from the image, record it as unknown.
- Use pixel centers with the upper left pixel at (0, 0), x right and y down. Identify endpoints on the visible band. Use the straight-segment rule below. Record endpoint uncertainty in pixels and support for each endpoint. Endpoint order carries no claim about carving order.
- End a visible trace at damage or occlusion. Record an unknown interval separately, with adjoining segment IDs and null endpoints where necessary. Never bridge a gap automatically. Confirm absence only within a named, fully inspectable region. Keep uncertain marks separate from observed segments.
- For each contact give the location, incident segment IDs and decision. A junction connects edges at a shared node. A crossing leaves two paths disconnected there. Record both alternatives when contact cannot be resolved. Preserve the original trace before splitting a segment.

## Straight-segment rule

Revision 2 replaces freehand centerline tracing before any readings were submitted. Work in original crop pixels. Each segment has exactly two distinct finite endpoints. Use one segment per uninterrupted straight run. Never import a drawn path or a font. Do not approximate surface wobble with a chain of short lines.

1. Locate the centers of the two supported ends independently. Enter their pixel coordinates and an uncertainty radius for each. Join the centers mathematically. Keep the measured tilt. No angle snapping, reflection or equalization of lengths is allowed in this record.
2. At a distinct bend record two segment IDs and a shared vertex, with the visible reason for the split. At a branch, record the contact on the parent separately. A geometric intersection by itself cannot establish connectivity. If a straight segment cannot represent the band within the recorded uncertainty, flag it for review.
3. Keep gaps out of the segment list. A gap may have one or two unknown endpoints. If the feature cannot be resolved, record that outcome. Never add a branch from an ideal example. The curator retains measurements separately from any future normalization.

The packet stores endpoints in `geometry.segments` as `id` and `ends`. Record confidence evidence in the accompanying `support` rows by segment ID. Coordinates refer to pixel centers, so x lies in [0, width − 1] and y in [0, height − 1]. Only the integer translation to the full image is active in this pilot. Do not submit examples or empty templates as independent readings.

## Reconciliation and export

The curator binds each reading to its source, form, crop and family after both submissions are locked. Keep both raw readings. Store the crop offset and every subsequent edit in order, including parameters, input and output IDs, reason and inverse. Never overwrite an original with an average.

For a crop starting at pixel (u, v), recover original pixels by adding (u, v). For each further affine map store the invertible matrix A and translation b in the convention q = A p + b. Undo it with p = A⁻¹(q − b) in reverse edit order. Keep the original vertices and the parent of each split. Reject singular maps, missing units or any round trip exceeding half the recorded coordinate increment on either axis. Keep measurement uncertainty separate from numerical round-trip error.

Match traces by visible support in the original frame, allowing reversed endpoint order. Report unmatched traces and ambiguous assignments. For matched endpoints report pixel distances and whether the two uncertainty disks overlap. Report visibility and contact decisions side by side. Disjoint disks, different connectivity or incompatible visibility trigger review. Preserve dissent and alternatives with an inclusion or exclusion reason. Any unresolved primary geometry stays out of the primary analysis.

The pilot needs an intact case, a damaged case and an actual disputed junction. If the contact candidate yields agreement, record that result and continue screening for a disputed case. Do not manufacture disagreement. Before expanding, replay both exports, check that unknown intervals and competing graphs survive, and review all three cases. Only then submit a candidate atlas for the remaining phase checks.
