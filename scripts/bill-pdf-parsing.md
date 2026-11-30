# Parsing payment statements from PDF (and why CSV is better)

Short note for the Nine-Year Ledger project. All examples are generic;
no real statement is included.

## Rule 1: export CSV first

Payment apps usually offer two exports:

- **CSV** (a spreadsheet file) — this is what finance tools accept. Export this whenever the app offers it.
- **PDF** (a stamped statement for proof) — made for humans to read, not for programs to import. Dashboards and import tools generally reject it.

If you have a choice, choose CSV. Only use the PDF route below when the app gives you nothing else.

## Rule 2: how the PDF route works

Statement PDFs are not tables — they are positioned words on a page.
The reliable way to read them is by word coordinates:

1. Run `pdftotext -bbox statement.pdf statement.html`. This dumps every
   word with its `xMin / yMin / xMax / yMax` position.
2. Group words into lines by page and `yMin` (words within a few points
   of each other vertically belong to the same line), then sort each
   line's words by `xMin` (left to right).
3. Detect record starts: a line that contains both a date
   (`YYYY-MM-DD`) and a long digit token (the order number). Each record
   runs until the next record start.
4. Pull fields by column position, not by guessing from the text:
   date, in/out, payment method, amount (the first `N.NN` number on
   the line), counterparty, and the order number (the long digit token).
   Wrapped text (a shop name split across two lines) needs joining by
   hand — check a few rows against the PDF with your eyes.
5. Verify totals before using the data: sum the parsed rows and compare
   against the statement's own totals. A one-cent difference means a
   row was misread.

## Rule 3: the shortened-order-number trap (read this before importing)

Statement PDFs often print a **shortened** order number — for example,
only the first 24 digits of a 28-digit ID. The CSV export prints the
full number.

That breaks duplicate detection: the dashboard already holds rows
keyed by the full number, and your PDF rows carry the short number,
so the dashboard sees every overlapping row as brand new and imports
it a second time. The totals double.

Safe procedure:

1. Import **only the date range the dashboard is missing**. Never
   bulk-import a range that overlaps what is already there.
2. Before importing, check the new order numbers against the ones
   already stored. Any match means "already there" — skip it.
3. After importing, report three numbers: added N entries, 0 duplicates,
   data now reaches DATE. If duplicates are not 0, stop and find out why.
4. Skip "not counted as income/expense" rows (internal transfers
   between your own accounts). They are not spending.

## What "done" looks like

Parsed rows sum exactly to the statement's totals; the import reports
"added N, duplicates 0"; the dashboard's newest date moves forward to
the statement's last day.
