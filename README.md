# GR-Fungi Atlas 1.3.0-rc1 — Data package

## Scope
This release candidate adds a normalized Darwin Core-style export of the 20 observation rows already present in the v1.2 workbook, isolates the 2023 first-national-record evidence from georeferenced observations, and documents the ACAM DwC-A import gate.

## Contents
- `GR_Fungi_Atlas_v1_3_0_RC1.xlsx` — workbook with all v1.2 sheets plus `DarwinCore_Export`, `TaxonEvidence_2023`, and `ACAM_DwC_Import`.
- `observations-darwincore.json` — 20 observation records.
- `observations-darwincore.csv` — flat CSV export of the same records.
- `taxon-evidence-2023.json` — seven taxon-level claims from Polemis et al. (2023); not counted as occurrences.
- `acam-import-manifest.json` — dataset metadata, public DwC-A endpoint and pending import protocol.

## Data quality rules
1. No coordinates or elevations are inferred from town/island names.
2. Missing coordinates and coordinate uncertainty remain null; text-only locations are flagged G0.
3. Codes `VK…`, `GK…`, `DS…`, `MG…`, `LK…` are transcribed collection labels cited in publications and authors' private fungaria, not institutional accession numbers.
4. The two 2024 literature references without specimen-level data remain `basisOfRecord=Occurrence` and are not represented as preserved specimens.
5. The seven 2023 taxa are taxon-level evidence until their specimen/event details are extracted from the full article.
6. ACAM imported occurrence count remains 0 until the Darwin Core Archive is retrieved, parsed and validated.

## Primary sources
- Kaounas et al. (2016), *Seven interesting basidiomycetes recorded in Greece for the first time*, Mycologia Montenegrina XIX:97–112. https://www.sbco.fr/pdf/MycolMontenXIX.pdf
- Polemis et al. (2023), *Mycological research and citizen science: morphological features and DNA sequencing reveal seven new species records for the Greek mycobiota*. https://doi.org/10.1080/11263504.2023.2176944
- Kaounas (2024), *New records for the Mycobiota of Greece*. https://doi.org/10.30616/ajb.1455074
- ACAM / GBIF dataset. https://doi.org/10.15468/fqkbkf

## Release state
**RC1 — not a completed final 1.3.0 application deployment.** The app source (`index.html`, `app.js`, `styles.css`) is not present in this repository. This package is suitable for review and data integration, but requires the site application source and verified ACAM archive import before the public Cloudflare Pages build can be called complete.
