# GR-Fungi Atlas 1.3.0 RC2 — ACAM archive import

## Source archive
- GBIF dataset: Agricultural University of Athens Mycological Collections (ACAM)
- Dataset key: `6b625ef7-24d6-471b-9f97-b88e43b4b367`
- DOI: `10.15468/fqkbkf`
- Uploaded archive: `gbif_dwca.zip`
- SHA-256: `ed2875d746afb329d381d10830234fd9578906be51b8100e5198bca182cfedce`
- EML rights URL: CC BY 4.0
- Multimedia-row license: all 134 records specify CC BY-SA 4.0.

## Imported data
- 43 Occurrence rows; all have `basisOfRecord=PreservedSpecimen`.
- 23 distinct scientificName values.
- 134 Multimedia records.
- 45 MeasurementOrFact records.
- 35 DNADerivedData records, each with ITS target gene data.
- Extensions were linked by the PlutoF core ID (the first `ID` column in `occurrences.csv`, e.g. `SPE2043921`) to each extension's `Core ID`. No orphan extension rows were found.
- The compact occurrence index is `data/acam-occurrences-index.json`. Its `records` array uses the `fieldOrder` array as its positional schema.

## Spatial quality
- 43/43 coordinate pairs are present and use WGS84.
- 8/43 records provide `coordinateUncertaintyInMeters`; 35/43 do not. Missing uncertainty remains null.
- No elevation value exists in the Occurrence core or the MeasurementOrFact extension.
- No coordinates were recalculated or inferred.

## Taxonomic identification quality
- `identificationQualifier=Correct`: 30 records.
- `identificationQualifier=Dubious`: 2 records (`Cortinarius croceus`, `Tricholoma batschii`).
- Qualifier blank: 11 records.
- All source qualifiers are retained verbatim; blank does not mean independently verified.

## Other source-field gaps
- `country=Greece` for all 43 records; `countryCode` is blank for all 43.
- `collectionCode=ACAM` for all 43; `institutionCode` is blank for all 43.
- `stateProvince` is populated in 5 records.
- Occurrence-core `datasetName` is `Citizens for FunDive`; the EML dataset title is Agricultural University of Athens Mycological Collections.

## Reproducibility
The original uploaded ZIP, SHA-256, raw CSV/XML members, normalized occurrence/extension exports, GeoJSON, import report and Excel workbook are included in the downloadable RC2 data package accompanying the release review. The repository index is a compact map-ready subset; raw source fields and extension detail remain in that package.

## UI/deployment status
This PR updates the data layer and provides a branch preview deployment. It does not merge or publish production, and it does not assert that a complete interactive website UI has been implemented. PR #1 remains draft.
