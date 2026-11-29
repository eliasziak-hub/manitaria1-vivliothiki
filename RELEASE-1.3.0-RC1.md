# GR-Fungi Atlas 1.3.0-rc1 — data release candidate

## Included data
- The RC1 workbook and the 20-record Darwin Core export from the current main dataset are included in this branch.
- The seven Greek first-record taxa from Polemis et al. (2023) remain a separate taxon-evidence resource, not event-level occurrence records. Their taxonomy/authorship notes are preserved.
- The 2016 paper's article-body title is used for the citation. The different heading printed in the volume contents page for the same page span is documented in sources.json for auditability.
- Published author/private fungarium labels are preserved as collection labels and are not represented as institutional accession numbers.
- No coordinates, elevation values, or locality centroids are fabricated; missing values remain null.

## ACAM import
- Dataset: Agricultural University of Athens Mycological Collections (ACAM).
- GBIF dataset key: 6b625ef7-24d6-471b-9f97-b88e43b4b367.
- DOI: 10.15468/fqkbkf.
- Offline importer: tools/import_acam_dwca.py.
- Instructions: tools/README-ACAM.md.
- Tests: tests/test_import_acam_dwca.py.
- GitHub Actions ran the three synthetic-archive tests successfully on the RC1 branch.
- **Real ACAM occurrence rows imported: 0.** The actual DwC-A ZIP has not yet been retrieved and parsed. Synthetic test archives are not ACAM data.

## Validation and release state
- The importer reads the Occurrence core specified by meta.xml and preserves original source fields, source-file/row provenance and archive SHA-256.
- The importer does not georeference text localities or reinterpret private voucher labels.
- Cloudflare Pages branch preview deployment succeeded. This is a data-layer release candidate, not evidence that a new application interface has been implemented or that the production site has changed.
- PR #1 remains a draft pending review and the real ACAM archive import.

## Primary sources
- Kaounas et al. (2016), *Seven interesting basidiomycetes recorded in Greece for the first time*, Mycologia Montenegrina XIX:97–112. https://www.sbco.fr/pdf/MycolMontenXIX.pdf
- Polemis et al. (2023), *Mycological research and citizen science: morphological features and DNA sequencing reveal seven new species records for the Greek mycobiota*. https://doi.org/10.1080/11263504.2023.2176944
- Kaounas (2024), *New records for the Mycobiota of Greece*. https://doi.org/10.30616/ajb.1455074
- ACAM / GBIF dataset. https://doi.org/10.15468/fqkbkf
