# Μανιτάρια της Ελλάδας — v0.6

## Russulaceae family review

- Added 69 Russulaceae review records: 38 Russula and 31 Lactarius/Lactifluus.
- Expanded the master register from 745 to 814 unique taxon names.
- Added 9 source records (S029–S037): Greek regional checklist, DNA-barcode paper, AUA thesis, Greek first-record paper, Andros study, preliminary HELECOS abstract, and nomenclatural databases.
- Added a Russulaceae filter in the standalone PWA and the no-iframe Blogger embed.
- Added offline-cached Russulaceae review data and bumped service worker cache to v0.6.0.
- Retained explicit caveats for the preliminary Russula records and conflicting Lactarius voucher determinations.
- Did not assign edibility/toxicity status without source evidence and did not reuse third-party photographs.
- Existing Blogger embed remains unchanged:
  `<div id="manitaria.pages" style="display:block;width:100%;max-width:100%;min-width:0;clear:both;"></div>`
  `<script src="https://manitaria.pages.dev/embed.js" defer></script>`

## Deployment

Upload the ZIP with `index.html` at archive root to the existing Cloudflare Pages project. This package has not been deployed automatically.
