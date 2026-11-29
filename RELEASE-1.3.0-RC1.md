# GR-Fungi Atlas 1.3.0-rc1 — data release candidate

This branch is a review candidate for the scientific data layer. It does not publish to Cloudflare Pages and does not change the default branch.

## Existing verified baseline
- 35 taxa and 20 occurrence rows are present in `GR_Fungi_Atlas_v1_2.xlsx`.
- 18 collection labels are cited across the 20 rows; these include author/private fungarium labels and are not represented as institutional accession numbers.
- The 2023 paper's seven national first-record taxa are taxon-level evidence only until event-level locality/date/voucher details are extracted from the full paper.
- Existing locality-only records remain G0; no town/island centroid coordinates or elevations are fabricated.

## Added in this RC1 branch
- Updated `sources.json` with expanded source-level notes for the 2016, 2023 and 2024 papers and explicit ACAM archive/import status.
- `acam-import-manifest.json`: ACAM dataset metadata and a controlled DwC-A import protocol. Imported ACAM occurrence count is 0.
- `taxon-evidence-2023.json`: seven 2023 taxa separated from event-level observations.
- A downloadable Excel RC1 workbook and data-package ZIP are supplied with the release candidate outside this repository branch.

## ACAM gate
Dataset: https://www.gbif.org/dataset/6b625ef7-24d6-471b-9f97-b88e43b4b367  
DOI: 10.15468/fqkbkf  
DwC-A endpoint: https://s3.hpc.ut.ee/plutof-public/original/3259fcad-fa36-4d5f-ad74-772f7916dc44.zip

The archive bytes have not yet been parsed. Do not claim any individual ACAM occurrence, catalog number or coordinate until the archive has been downloaded, parsed and validated.

## Important deployment limitation
The repository contains data files and workbooks but does not contain the website application source (`index.html`, `app.js`, `styles.css`). Therefore this PR cannot by itself deploy the 1.3.0 web interface to Cloudflare Pages. The site source or its deployment package must be added to the workflow before a full web release.

## Primary sources
- Kaounas et al. (2016), *Seven interesting basidiomycetes recorded in Greece for the first time*, Mycologia Montenegrina XIX:97–112. https://www.sbco.fr/pdf/MycolMontenXIX.pdf
- Polemis et al. (2023), *Mycological research and citizen science: morphological features and DNA sequencing reveal seven new species records for the Greek mycobiota*. https://doi.org/10.1080/11263504.2023.2176944
- Kaounas (2024), *New records for the Mycobiota of Greece*. https://doi.org/10.30616/ajb.1455074
- ACAM / GBIF dataset. https://doi.org/10.15468/fqkbkf
