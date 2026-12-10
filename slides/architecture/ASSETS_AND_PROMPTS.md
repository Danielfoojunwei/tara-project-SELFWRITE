# Research-deck architecture assets

Mode: built-in ChatGPT `image_gen` tool, infographic-diagram / scientific-educational. Final assets were copied into this project and inserted into the existing native Google Slides deck. This file documents artwork, not new scientific measurements.

## Final assets

- `assets/selfwrite-full-architecture.png`: full current SELFWRITE pipeline and expanded decoder/MLP. Final edit call: 2026-12-10T15:35:29.224Z. Used on slide 10.
- `assets/selfwrite-design-strip.png`: compact main-methods version of the same verified data flow. Final edit call: 2026-12-10T15:38:36.166Z. Used on slide 7.
- `assets/historical-causal-architecture.png`: separate historical Smaug sparse update, gate/up interaction, actual native logits, and single-token reporting intervention. Final edit call: 2026-12-10T15:37:49.853Z. Used on slide 11.

The exact six generation/edit tool-call sources, including complete prompts and input image paths, are preserved in `imagegen-call-records.json`. Earlier attempts are included for lineage; only the three assets above are final. Original generated images remain untouched under the Codex generated-images directory.

## Accuracy checks used in selecting the final versions

Current architecture: full Q/A records are shown as archived but absent from the author's planning context; inspection summaries feed both SELF and the external constructor. Matching applies to edited arms, while the frozen checkpoint bypasses edit matching. The expanded block is a decoder schematic, not an exact map of every hybrid block. Down-projection dimensions are B[d,r] and A[r,d_ff]; no additive position embeddings are implied. Audits and successor behavior are separate stages.

Historical architecture: eight sparse entries across four MLP sites, rank one per edited projection, are kept separate from the current three-SELF cohort. Native BF16 logits show a frozen tie and edited strict preference. The early-word-to-report connection is intervention-supported; the intervening upstream circuit is explicitly unresolved. The failed eight-source transfer test is printed directly on the figure.

Charts were generated from source-linked records using Python/matplotlib, not imagegen. Native narrative text, speaker notes and references remain editable. AI-generated diagram lettering was visually checked in the exported native PDF.

## Delivery

`presentation-final.pdf` is the actual native export of the revised 12-slide deck. `raw-final.json` records the readback revision. `delivery-audit.json` contains asset hashes and final order; `renders-final/` holds all reviewed slides. Older review images and previous asset versions are not final deliverables.
