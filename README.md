# GR-Fungi Atlas 1.3.0-RC2 — Data package

## Scope
This release candidate keeps literature-derived observations separate from the newly parsed ACAM herbarium archive. The existing literature-derived Darwin Core export contains 20 observations. The ACAM archive adds 43 additional Occurrence core rows and 214 linked extension rows.

## Contents in this repository
- `GR_Fungi_Atlas_v1_3_0_RC1.xlsx` — baseline workbook from the RC1 data layer.
- `observations-darwincore.json` / `observations-darwincore.csv` — 20 literature-derived occurrence rows from the earlier register.
- `taxon-evidence-2023.json` — seven taxon-level records from Polemis et al. (2023), not event-level occurrences.
- `data/acam-occurrences-index.json` — 43 actual ACAM occurrence records with source coordinates and uncertainty fields for map/data integration.
- `acam-import-manifest.json` — imported record counts, source archive SHA-256, license and data quality notes.
- `tools/import_acam_dwca.py` / `tests/test_import_acam_dwca.py` — offline ACAM Occurrence-core importer and synthetic test suite.

The full ACAM workbook, original uploaded DwC-A ZIP, all source CSV/XML members and complete linked Media, MeasurementOrFact and DNADerivedData extension exports are provided in the downloadable `GR_Fungi_Atlas_v1_3_0_RC2_ACAM_Data_Package.zip` supplied with this release review.

## ACAM import result
- 43 Occurrence rows; all `PreservedSpecimen`.
- 23 distinct scientific names.
- 134 Multimedia rows, 45 MeasurementOrFact rows, 35 DNADerivedData rows (ITS).
- All 43 records have a source latitude/longitude pair and `geodeticDatum=WGS84`.
- `coordinateUncertaintyInMeters` is supplied for 8 records and blank for 35. Missing values remain null.
- No elevation values are present in the Occurrence core or the MeasurementOrFact extension.
- `country=Greece` in all 43 records, but `countryCode` is blank in all 43.
- `collectionCode=ACAM`; `institutionCode` is blank in all 43.
- Identification qualifier: 30 `Correct`, 2 `Dubious`, 11 blank.
- All 214 extension rows join to an existing PlutoF core ID; no orphan rows were found.

## Data quality rules
1. No coordinates or elevations are inferred from town/island names.
2. Missing coordinate uncertainty remains null; no uncertainty values are estimated.
3. ACAM catalogNumber and the source PlutoF ID are preserved exactly as published in the archive.
4. The 2023 taxa remain separate taxon-level evidence until their record-level specimen/event metadata is independently extracted.
5. The 20 earlier literature-derived records and the 43 ACAM records remain distinct source groups; potential matches must be resolved by explicit crosswalk, not deduplicated by name alone.

## Licensing
- The ACAM EML metadata links to CC BY 4.0 at dataset level.
- Each of the 134 multimedia rows specifies CC BY-SA 4.0. Follow each media row's own license when reusing an image.

## Primary sources
- Kaounas et al. (2016), *Seven interesting basidiomycetes recorded in Greece for the first time*, Mycologia Montenegrina XIX:97–112. https://www.sbco.fr/pdf/MycolMontenXIX.pdf
- Polemis et al. (2023), *Mycological research and citizen science: morphological features and DNA sequencing reveal seven new species records for the Greek mycobiota*. https://doi.org/10.1080/11263504.2023.2176944
- Kaounas (2024), *New records for the Mycobiota of Greece*. https://doi.org/10.30616/ajb.1455074
- ACAM / GBIF dataset. https://doi.org/10.15468/fqkbkf

## Release state
**RC2 — data-layer release candidate, not final public application release.** The branch contains the ACAM occurrence index and data manifest. The Cloudflare Pages preview deployment does not by itself prove a fully implemented interactive fungi atlas UI. The web application source files (for example `index.html`, `app.js`, `styles.css`) are not included in this repository tree. PR #1 remains a draft pending review and integration of the site application source.
