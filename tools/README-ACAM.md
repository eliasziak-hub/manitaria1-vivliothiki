# ACAM Darwin Core Archive importer

Offline importer for the ACAM Darwin Core Archive. It parses the Occurrence core and the declared Multimedia, MeasurementOrFact and DNADerivedData extensions in `meta.xml`.

## Run
```bash
python tools/import_acam_dwca.py /path/to/acam-dwca.zip --out-dir build/acam
```

Outputs:
- `acam-occurrences.json` — Occurrence core with original source fields, source-file/row provenance and linked extension rows.
- `acam-occurrences.csv` — normalized flat occurrence export.
- `acam-occurrences.geojson` — map-ready point features where source coordinates are present.
- `acam-media.csv`, `acam-measurements.csv`, `acam-dna_data.csv` — separate extension exports.
- `acam-import-report.json` — archive SHA-256, row counts, extension orphan count and coordinate coverage.

The extension join uses the core's `dwc:id` value (the source `ID` column) and each extension's `dwc:coreid`. Missing coordinates and uncertainty remain null. The importer does not infer elevations, georeference text-only localities, or rewrite specimen catalogue numbers.

## Tests
```bash
python -m unittest discover -s tests -v
```
Tests build synthetic archives and verify extension joins, null handling, orphan reporting and export outputs. Synthetic fixtures are not source archive records.
