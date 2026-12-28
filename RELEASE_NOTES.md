# Custom Certificate Template - Odoo 20

Module: `bhs_elearning_certification_template`
Version: `20.0.1.0.3`

## Changes

Keep selection key `bhs_certificate`. Odoo 20 splits this key into `layout_template='bhs'` and `layout_color='certificate'`; report condition therefore checks `bhs`. Adapt the QWeb template and styles to the Odoo 20 survey report. Position the background inside the page so PDF export stays on one page. Show distinct text for passed and failed certifications.

### 20.0.1.0.3

- Keep all text between the shapes on both sides of the BHS certificate. Names longer than 20 characters use a smaller size so long values stay on one page.
- Cover the full page with the background. The page color behind it was black and showed as a strip on the right and bottom edges.
- Remove faint table lines and an unused Lobster font declaration that pointed to a missing module.

## Verification

Fresh install on Odoo 20 CE and EE: 4 tests per edition, 0 failures, 0 errors; 2 tests belong to this module. PDF export passed for `bhs_certificate` and core `modern_company`, each with passed and failed results, on both editions. All 8 PDFs had one page. BHS PDFs contained the embedded background, BHS table, recipient, course and correct pass/fail text. Core PDFs retained their standard content.

20.0.1.0.3 on Odoo 20 CE and EE: 3 module tests per edition, 0 failures, 0 errors. Short, long and Vietnamese values were rendered to PDF and checked at 200 dpi: one page, no dark pixels on the page edges, no text over the shapes. The 8 core layouts rendered the same as before.

## Limits

PDF fixtures use a zero threshold for the passed case and an unmet threshold for the failed case. A completed interactive exam was not tested.
