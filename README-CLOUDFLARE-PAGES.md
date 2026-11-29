# Μανιτάρια της Ελλάδας — Cloudflare Pages PWA v0.9.0

Πλήρες output directory για Cloudflare Pages. Το `index.html` βρίσκεται στη ρίζα (root). Η ενσωμάτωση Blogger παραμένει χωρίς iframe μέσω του `embed.js` και του Shadow DOM.

## Περιεχόμενα
- `index.html`, `app.js`, `styles.css`: αυτόνομη εφαρμογή PWA.
- `embed.js`: ενσωμάτωση στο Blogger χωρίς iframe, μέσα στο `#manitaria.pages`.
- `Blogger-embed-no-iframe.html`: το snippet Blogger, παραμένει σταθερό.
- `data/species.json` και `data/species-register.csv`: ενιαίο μητρώο 830 μοναδικών ονομασιών taxa.
- `data/agaricaceae-review.json/.csv`: 27 εστιασμένες καρτέλες επανεξέτασης.
- `data/agaricaceae-crosswalk.json/.csv`: ιστορικές και τρέχουσες ταξινομικές αντιστοιχίσεις.
- `data/agaricaceae-review-summary.json`: μετρικές, πηγές και σημειώσεις ασφάλειας/ταξινομίας.
- `data/sources.json`: 66 βιβλιογραφικές/θεσμικές πηγές.
- `sw.js`, `manifest.webmanifest`, `icons/`: PWA και offline cache.
- `_headers`: CORS για ανάγνωση `/data/*` από Blogger.

## Μεθοδολογία Agaricaceae (v0.9)
Η ειδική ανασκόπηση περιλαμβάνει 27 καρτέλες: εννέα Agaricus του πίνακα δημοφιλών αυτοφυών ειδών ΥΠΕΝ 2019, Agaricus xanthodermus, Macrolepiota procera, Chlorophyllum rhacodes, Chlorophyllum molybdites, τα 11 Lepiota της μελέτης Αγράφων (2010) και επιπλέον Lepiota που περιλαμβάνονται στον δηλητηριώδη πίνακα ΥΠΕΝ. Η αναφορά σε εθνικό τεχνικό κατάλογο δεν αποτελεί ατομική πιστοποίηση ασφάλειας ή εδώδιμου χαρακτήρα.

Η μελέτη Agrafa 2010 εξέτασε 41 δείγματα, αναγνώρισε 11 taxa και κατέθεσε τα δείγματα στο ερμπάριο ATHU-M. Τέσσερα taxa ήταν νέες αναφορές για την ελληνική βιβλιογραφία. Το προσβάσιμο abstract δεν παραθέτει ατομικούς αριθμούς καταλόγου ανά είδος, επομένως το μητρώο δεν κατασκευάζει voucher codes. Η ταυτοποίηση Lepiota μπορεί να απαιτεί μικροσκοπικά χαρακτηριστικά, όπως pileipellis, βασιδιοσπόρια και χηλοκυστίδια.

### Οικογενειακή ταξινομία
Η ελληνική εργασία του 2010 και παλαιότερες πηγές χρησιμοποιούν ευρεία Agaricaceae για το γένος Lepiota. Η πρόσφατη φυλογενετική εργασία Zhou & Bau (2026) τοποθετεί Lepiota και Echinoderma στη Verrucosporaceae. Για αυτό: (α) τα Lepiota/Echinoderma διατηρούνται στο review cohort «Agaricaceae — ιστορική/λειτουργική ενότητα», (β) το πεδίο `Family` χρησιμοποιεί Verrucosporaceae, (γ) το παλιό όνομα διατηρείται στο crosswalk. Το Lepiota aspera αντιστοιχίζεται στο Echinoderma asperum σύμφωνα με Index Fungorum. Οι ορθογραφικές παραλλαγές Agaricus silvicola → Agaricus sylvicola και Agaricus silvaticus → Agaricus sylvaticus επιλύθηκαν με τα αντίστοιχα Index Fungorum RecordIDs 546340 και 244265· η ακριβής γραφή της πηγής διατηρείται χωριστά.

### Ασφάλεια και τοξικολογία
Το πόρισμα ΥΠΕΝ 2019 περιλαμβάνει Agaricus xanthodermus και έξι Lepiota στον πίνακα δηλητηριωδών. Η χημική μελέτη Sarawi et al. (2022) ανίχνευσε αματοξίνες σε δείγματα Lepiota subincarnata και L. brunneoincarnata. Η μη ανίχνευση αματοξινών σε δείγματα άλλων ειδών δεν αποδεικνύει εδώδιμο χαρακτήρα ή ασφάλεια. Όλες οι καρτέλες προειδοποιούν ότι η εφαρμογή δεν πιστοποιεί κατανάλωση.

Το πεδίο «ομάδα ελέγχου» χρησιμοποιείται για να βρίσκονται στο ίδιο φίλτρο τα παλαιότερα ελληνικά Lepiota, χωρίς να παραποιείται η σημερινή οικογενειακή ταξινομία. Το φίλτρο εμφανίζεται ως «Agaricaceae / ιστορικά Lepiota».

## Έλεγχοι
- 830 μοναδικά IDs και 830 μοναδικές ονομασίες στο μητρώο.
- 647 Basidiomycota και 183 Ascomycota.
- 68 πηγές στο μητρώο πηγών.
- 58 ονομασίες στο λειτουργικό review cohort Agaricaceae (43 τρέχουσες Agaricaceae και 15 Verrucosporaceae/Lepiota-Echinoderma).
- 27 εστιασμένες καρτέλες στο αρχείο Agaricaceae Review.
- 22 εγγραφές με ρόλο προειδοποίησης ασφάλειας και 791 υποψήφιες εγγραφές προς αξιολόγηση.
- Η JavaScript, τα JSON, η δομή ZIP και το `index.html` στη ρίζα ελέγχονται πριν από τη δημοσίευση.

## Δημοσίευση
Στο Cloudflare Pages project `manitaria`, κάνε νέα Direct Upload με το ZIP της v0.9. Το Blogger snippet δεν αλλάζει:

```html
<div id="manitaria.pages" style="display:block;width:100%;max-width:100%;min-width:0;clear:both;"></div>
<script src="https://manitaria.pages.dev/embed.js" defer></script>
```
