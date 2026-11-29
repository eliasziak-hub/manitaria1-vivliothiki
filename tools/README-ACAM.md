# ACAM Darwin Core Archive importer

Offline, reproducible importer for the ACAM dataset's Darwin Core Archive (DwC-A). It reads the ZIP supplied by the user; it does not download data, geocode localities, infer elevations, or convert author-private voucher labels into institutional accessions.

## Run

\`\`\`bash
python tools/import_acam_dwca.py /path/to/acam-dwca.zip --out-dir build/acam
\`\`\`

Outputs:
- \`acam-occurrences.json\` — normalized Darwin Core fields plus verbatim \`sourceFields\`, archive/row provenance, SHA-256 and validation issues.
- \`acam-occurrences.csv\` — flat export.
- \`acam-import-report.json\` — archive checksum, row counts, coordinate coverage and validation summary.

The parser reads the Occurrence core specified by \`meta.xml\`. It does not merge Identification or Multimedia extension rows. Missing or partial coordinates remain null. Institution/collection/catalogue fields are preserved exactly as provided by ACAM.

## Tests

\`\`\`bash
python -m unittest discover -s tests -v
\`\`\`

Tests generate synthetic Darwin Core Archives. They test parser behavior only and are not ACAM occurrence data.
