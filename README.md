# 9 Years of Receipts, One Spinning Globe

> Turn nine years of scattered orders from five shopping, food, and travel platforms into one searchable ledger with a 3D globe — so you can finally see where the money went, city by city, instead of guessing.

This is a step-by-step tutorial (a "nanny-level" guide: every step is written so you can copy it and follow it). It rebuilds a real project: a person's nine years of orders, fused into one ledger, then published as a phone-first web page with a 3D globe. Tap any city on the globe and you see how many days were spent there and how much money went there. Press play and nine years of footsteps light up one year at a time.

**Every number, city, and date in this repo is fictional sample data, clearly labeled "sample".** No real personal information is in here. The private version of this ledger is never published; only the sample version is shared. See [Privacy](#privacy-private-version-stays-private) for the exact rules.

---

## Three things first

1. **No real data in this repo.** All cities are invented (Harbor City, Cloud Town, Riverton...). All amounts are sample figures like $1,234.56. If you follow this guide with your own orders, keep your private version private and publish only a sample version like this one.
2. **You do not need to know how to code.** The whole flow runs on one AI assistant (Muse or Codex — pick either) plus a browser and a spreadsheet. Every step comes with a prompt you can paste as-is. See [Choose your copilot](#choose-your-copilot-muse-or-codex).
3. **Decide the rules before you touch the numbers.** Every failure in this project came from loose rules, never from the technology. The caliber table in [Step 0](#step-0-prep-tools-folders-and-the-caliber-table) is the foundation for everything after it.


### Words used in this guide, in plain words

You do not need to know these before you start. Each one is explained here once, in everyday words, so nothing in the steps below is a mystery.

- **Caliber** — the exact rule for what counts. Example: "only orders marked *successful* count, and we use the *amount actually paid*." Every platform gets its own caliber, written down before counting.
- **Static page** — a web page that is just files. No server, no database. You open it and it works.
- **JSON** — a plain-text way of storing lists and tables, so both people and programs can read them. It looks like `"name": "Harbor City"`.
- **Dedupe** — removing copies so the same order is never counted twice.
- **CDN** — a public file cupboard on the internet that your page borrows files from. Borrowing is convenient until the cupboard is unreachable — then your page breaks.
- **404** — the internet's way of saying "that file does not exist here."
- **WebGL** — the browser's built-in ability to draw 3D. Some old phones do not have it.
- **Reconciliation** — coming back later to check whether what you predicted actually came true, and admitting it either way.
- **Caliber table / decision log** — the notebook where every counting rule is written down with its date and reason, so nobody changes the rules quietly later.

## The nine steps at a glance

| # | Step | What comes out |
|---|------|----------------|
| 0 | Prep: tools, folders, caliber table | Project folder, decision log |
| 1 | Collect orders, one platform at a time | Raw text files, batch by batch |
| 2 | Clean: turn raw text into order tables | One `orders.json` per platform |
| 3 | Verify with scripts | Recomputed totals, dedupe log, gaps list |
| 4 | Fuse into trips and cities | `trips`, `cities.json` |
| 5 | Build the analysis layers | Overview, timeline, reconciliation, predictions |
| 6 | Build the static space | One `index.html`, 9 tabs |
| 7 | 3D globe, part 1: make it spin | Local library, no CDN, WebGL fallback |
| 8 | 3D globe, part 2: names, tap cards, slow replay | HTML labels, city cards, 2.6-second replay |
| 9 | Polish, effects, and acceptance | Effects table, 3 acceptance gates |
| — | Privacy + maintenance | Zero-residue checklist, yearly top-up routine |

---

## Choose your copilot: Muse or Codex

Both tools can do every step in this guide. The prompts in [Paste-ready prompts](#paste-ready-prompts) are identical for both — paste them as-is. What differs is setup and how the work gets done.

### Muse path

**What it is.** Muse is an AI assistant you talk to in chat. It can read your files, run scripts, and build the web page for you as a hosted page (called a "space").

**Setup.**

1. Open Muse and start a new chat for this project. Name it something like "Nine-Year Ledger" so the work stays in one place.
2. Tell Muse where your project folder lives, or upload the files as you go. Keep everything in the folder from [Step 0](#step-0-prep-tools-folders-and-the-caliber-table) — do not paste thousands of orders into chat.
3. Work through the steps in order. Paste the prompt for each step, then check its output before moving on.

**How each step works with Muse.**

- Steps 1–5: Muse reads the raw files you saved, cleans them, runs the verification scripts, and writes the fused data files. You review the numbers it reports.
- Step 6–9: Muse builds the single-file page and the 3D globe, then shows you the finished page as a card. Open it on your phone to verify (see [Acceptance](#step-10-acceptance-three-gates-before-you-call-it-done)).
- When something looks wrong, say so in plain words and tell Muse which file to check. It re-reads the file; it does not guess.

**Troubleshooting (Muse).**

- *Muse says a login expired.* Do not re-log-in right away. Ask it to open the order page itself and look first — cloud sessions and phone sessions are separate, and a "logged out" report is often wrong. If a real login is needed, you do the verification yourself in the browser; never paste passwords into chat.
- *The chat feels slow or truncated.* That is the sign your batches are too big. Go back to Step 1: max 5 pages per batch, raw text in files, only counts in chat.
- *A number looks wrong.* Ask Muse to show the source file and line it came from. Never accept a number without a source.

### Codex path

**What it is.** Codex is an AI coding agent you drive from your terminal. It works directly in your project folder: it reads files, writes scripts, and builds the page as local files you open yourself.

**Setup.**

1. Install Node.js first (the LTS version from nodejs.org), then install the Codex CLI:
   ```bash
   npm install -g @openai/codex
   ```
2. Sign in with your ChatGPT account. Run:
   ```bash
   codex
   ```
   and follow the sign-in prompt in your browser.
3. Go into your project folder and start interactive mode:
   ```bash
   cd ~/nine-year-ledger
   codex
   ```
   If the folder is not a trusted directory, Codex will tell you — add the flag:
   ```bash
   codex --skip-git-repo-check
   ```
4. Work through the steps in order. Paste the same prompts from [Paste-ready prompts](#paste-ready-prompts) into the Codex prompt.

**How each step works with Codex.**

- Steps 1–5: Codex reads the raw files in `raw/`, writes the cleaned `orders.json` files into `data/`, and runs `scripts/aggregate.py` to compute the fused data. Check the totals it prints before moving on.
- Steps 6–9: Codex writes `site/index.html` and `site/assets/` in your folder. You verify by opening `site/index.html` in a browser on your computer, then on your phone (see [Acceptance](#step-10-acceptance-three-gates-before-you-call-it-done)). To publish, upload the `site/` folder to any static host (for example GitHub Pages).
- When something looks wrong, tell Codex the file and the line. It re-reads the file; it does not guess.

**Troubleshooting (Codex).**

- *`codex: command not found`.* The npm global bin folder is not on your PATH. Run `npm bin -g` to see where it is, add that folder to your PATH, open a new terminal, and try again.
- *Sign-in expired or a blank auth error.* Run `codex` again and sign in with your ChatGPT account. Do not paste passwords or API keys into the terminal or into chat.
- *Codex refuses to work in the folder.* You are probably in a non-trusted directory. Re-run with `codex --skip-git-repo-check`, or move the project into a folder you trust.
- *Edits land in the wrong place.* Check where you are first: run `pwd` and `ls` before pasting a prompt. All paths in this guide are relative to the project folder.
- *A number looks wrong.* Ask Codex to print the source file and line it came from. Never accept a number without a source.

### Which one should you pick?

Pick the one you already use. The work is the same; only the seat is different. If you like chatting and having the page built for you, use Muse. If you like the terminal and want the files on your own disk, use Codex. Either way, the prompts, the folder layout, the caliber table, and the acceptance gates in this guide are identical.

---

## Step 0: Prep — tools, folders, and the caliber table

Prep takes half a day and saves a week. Get three things ready before you start: tools, folders, and a caliber decision table.

### What you need

| Item | Notes |
|------|-------|
| Accounts on five platforms | Sample mix: 3 shopping platforms, 1 food-delivery platform, 1 travel platform. Each must open an "All orders" list. |
| One AI assistant | Muse or Codex — either works. It must be able to read files, run scripts, and edit a web page. |
| A project folder + a phone | All working files go in the folder below, never scattered in chat. The phone is for final acceptance — only the real phone counts, not a computer screenshot (see Step 10). |

### Create the folders first

```text
nine-year-ledger/
├── raw/            # Raw text from each collection batch, one file per batch, never edited
├── data/           # Cleaned order tables: orders.json, one per platform
├── build/          # Fused output: trips table, cities.json
├── site/           # Final page: index.html + assets/ (library and textures)
├── scripts/        # Aggregation and verification scripts
├── decisions.md    # Caliber decisions go here
└── gaps.md         # Things you could not find go here — never guessed
```

### The caliber decision table: decide first, count second

Every platform must answer the same four questions. Write the answers in `decisions.md`. After that, nobody — including the AI — changes them without a dated note.

| Question | Sample answer (adapt to your platforms) |
|----------|------------------------------------------|
| Which status counts as "successful"? | Sample: Shop A counts only "Transaction successful"; Shop B counts only "Completed"; the travel platform counts only "Trip completed". Refunds get their own column. |
| Which amount field do you take? | Sample: always take "amount actually paid". A platform with no paid-amount field takes "amount shown on page", in a separate column. |
| Can different calibers be added together? | No. Paid amounts, shown amounts, and mixed labels live in three separate columns. The page labels each one. They are never merged into one total. |
| What if the amount is missing? | Record it as "unknown". It does not enter any total. Next to each total, note "plus N orders with unknown amounts". |

**The easiest way to fail here:** changing the caliber halfway through. That voids everything counted before. If you truly must change it, write the date and reason in the decision log, and recount every affected platform from scratch. Never mix old and new rules.

---

## Step 1: Collect orders, one platform at a time

A nine-year ledger is easily thousands of orders across dozens of pages. Reading them all at once guarantees truncation, lost orders, and wrong counts. The correct posture is small batches.

### The standard loop (repeat for every platform)

1. **Check the login first.** Open the order page and confirm you can see the account name and the order list before starting. If the AI says "logged out", ask it to open the page and look first — do not re-log-in on its word alone. Cloud sessions and phone sessions are separate; when reporting a problem, say which one you checked.
2. **Max 5 pages per batch.** Open 5 pages of orders, save the raw text as one file, then read the next batch. Name files with the page range and a cursor, for example `raw/shop_a_p001-005.txt`.
3. **Only counts in chat.** Each batch reports just "this batch: N orders, running total: N orders, running amount: $X". The raw text stays in files, never pasted into chat.
4. **Save first, count second.** Never reverse the order. If a page truncates or a session drops, resume from the saved cursor — do not re-read from the top.
5. **Finish one platform before starting the next.** Five ledgers are collected, stored, and verified separately. A stuck platform never pollutes another platform's totals.

### What each batch report looks like

```text
Platform: Shop A (sample)
Batch: p011-015
Orders this batch: 48
Running total: 512 orders
Running amount: $--,---.-- (paid-amount caliber, sample omitted)
Issues: 1 order with missing amount, added to the gaps list
```

### Why saving raw files matters

Chat history gets compressed and truncated; thousands of orders pasted into a conversation will be lost sooner or later. Files do not. Every later step — verification, reconciliation, revision — goes back to these raw files. They are the originals; the cleaned tables are only copies.

**Login pitfall.** If the same platform keeps failing to log in, stop. Repeated retries deepen the platform's fraud-control suspicion and can lock the account. Hand the browser to the account owner for one manual verification instead of trying ten times.

Finish one platform completely before analyzing anything. Next, those raw files get washed into clean order tables.

---

## Step 2: Clean — turn raw text into order tables you can do math on

Cleaning does four things only: filter states by the caliber table, take amounts by the caliber table, dedupe, and mark the unknown as unknown. Nothing more.

### Fields to keep per order

| Field | Notes |
|-------|-------|
| `order_id` | The order number. Dedupe and reconciliation both depend on it. If a platform gives no order number (some group-buy and food-delivery exports do not), build a temporary key from "date + amount + shop name" and note that you did. |
| `date` | Order date, normalized to `YYYY-MM-DD`. If the platform gives no date at all, leave it blank. Never substitute the collection date. |
| `title` / `shop` | Product name and shop name, copied word-for-word, never rewritten — later grouping and city lookup both run on the original keywords. |
| `amount_paid` | Amount actually paid. Leave blank when missing. |
| `amount_shown` | Amount shown on the page. Separate column from `amount_paid`. Never added together (see Step 0). |
| `status` | Copy the raw status, then map it to "successful / not successful / undecided" using the caliber table. |

### Three iron rules of cleaning

1. **Status follows the caliber table only.** If the table says only "Transaction successful" counts, then "Transaction closed" and "Refund successful" do not enter the success count — even if the money looks spent.
2. **Dedupe only by order number.** If the same number shows up twice, check first whether the collection pass read one overlapping page twice. If so, delete one row and log which row and why. If the numbers differ but the content looks similar, do not delete by feel.
3. **Unknown is unknown.** Missing amounts, missing dates, unreadable statuses get marked unknown and go on the gaps list. The gaps list ships with the results. Never fill gaps with estimates.

### What the delivery looks like (all sample)

Sample: Shop A has 640 orders shown, of which 610 succeeded, paid total $00,000.00 (sample figures omitted); plus 3 orders with unknown amounts and 2 duplicate rows removed — see the gaps list. One short summary like this per platform. All five summaries must exist before you move on.

---

## Step 3: Verify with scripts — every number must be recomputable

A hand-copied total is only a draft. Every number you deliver must be recomputed by a script from the saved files, and the two must match before it counts.

### Verification checklist

1. **Recompute counts and amounts.** A script reads the order tables in `data/`, sums them per platform and per caliber, and compares each line against the hand-written summary. A one-cent difference gets investigated.
2. **Check duplicates.** Dedupe the whole table by `order_id`; then check "same day + same amount + same shop" for suspicious double-rendered rows, and confirm each one by hand.
3. **Check coverage.** For each platform, record: order dates from when to when, how many pages the site shows, how many pages you actually collected. Write shortfalls honestly, for example: "site shows 320 orders, collected 318, 2 unaccounted for" (sample wording).
4. **Spot-check the originals.** Pick 10 random orders and check amount and status against the raw files in `raw/`. If the copy is wrong, fix the copy. The originals never change.

### Verify a second AI's analysis too

If a second AI writes a deep analysis, verify every number it gives against your order tables before using it. When verification finds an error, correct it in the open and cite the source file — do not silently fix it. A ledger earns trust by admitting mistakes. The three most common analysis errors: adding amounts of different calibers together, counting cancelled orders as successful, and splitting a bundled package price across single cities.

### What verification produces

- One summary per platform (counts, amounts, caliber, coverage)
- A duplicate-deletion log (which row, on what basis)
- A gaps list (N orders with unknown amounts, N without dates, N not collected)
- An updated decision log (every new caliber decision from this round)

Now the five ledgers are each clean. Next they get fused — the point where this stops being "bookkeeping" and starts being "understanding nine years".

---

## Step 4: Fuse — grow "trips" and "cities" out of the orders

Every dot and every route line on the globe comes from the city table produced on this page. Table first, globe second.

### Trips first, then cities

1. **Build trips.** Group travel orders into trips by time window: flights, hotels, and local spending from the same stretch of days become one trip, with an ID, start/end dates, and a city list. A multi-city package (sample: a two-city combo tour) stays one trip — do not split it.
2. **List the cities.** Pull them from hotel-order cities, flight arrival cities, and food-delivery consumption cities, then dedupe. Look up each city's latitude and longitude from public map data and note the source.
3. **Three kinds of dots.** **Visited** — actually went there. **Base** — lived there long-term, shows up again and again; marked separately. **Ghost** — booked then cancelled, never went; do not delete it, keep it in another color. It is part of the ledger too.

### How stay length is counted

- **With hotel records:** add up nights from check-in to check-out (sample: one city, 3 stays, 9 nights total, recorded as 9 nights).
- **Long-stay bases:** estimate from the time span of that city's orders and label the caliber (sample: "span about X days"). Never mix this with hotel nights.
- **Ghost cities:** 0 days, labeled "never went", with the cancelled amount attached.
- **Cannot compute:** leave blank as "to be confirmed". Never fill with an average.

### How city spend is counted

Add up three kinds of money: that city's hotels, flights to that city, and local food-delivery spending in that city. Sum each platform by its own caliber and label the total "verifiable from the ledger".
For package trips that cannot be split, write only the whole-trip total and label it (sample: "City A + City B whole trip $0,000, not split").
Every city's number must be traceable back to the order table. If it cannot be traced, it does not go on the page.

### City table fields (`cities.json`)

```json
{
  "name": "Harbor City",
  "lat": 34.10,
  "lng": 118.40,
  "type": "base | visited | ghost",
  "firstYear": 2019,
  "stay": "9 nights total",
  "spend": 1234.56,
  "spendNote": "Hotels + flights + local spending, verifiable from the ledger"
}
```

A complete sample file is in [`demo-data/cities.demo.json`](demo-data/cities.demo.json). **Rule: arc endpoint names must match city `name` values character-for-character.** A short name in an arc that does not exactly match the city's full name will silently fail to draw (see [Step 7](#step-7-3d-globe-part-1-make-it-spin), Pitfall 3, and the pitfalls table).

---

## Step 5: Analysis layers — every section derives from fields

Analysis is not impressions. Each section first states where its data comes from and how it is computed, then gives the conclusion.

| Section | Where it comes from |
|---------|---------------------|
| Overview | The five platform summaries side by side: order counts, amounts, coverage. Different calibers labeled separately, never merged into one fake "total spending" number. |
| Timeline | Split the nine years into stages by order density and trip records (sample: school years, first job, going abroad...). Each stage gets a date range, a headline event, and stage totals, all traceable to the order tables. |
| Trip ledger | The trips from Step 4, one row each: dates, cities, transport, lodging, whole-trip amount. Package trips stay one row. |
| Reconciliation room | See the dedicated section below. |
| Behavior patterns | Count patterns from the fields: ordering hours, repeat shops, cancellation rate, average-order change... Every pattern ships with its sample size. If it cannot be counted, it is not written. |
| Taste map | Group food-delivery orders by shop name and dish keywords, then count taste preferences. Fix the keyword list first; spot-check the grouping. |
| Predictions | Only judgments that can be verified later, based on past patterns — and each one registers a check date on the spot (see the reconciliation room). If unsure, write "cannot tell". Never invent one. |

### The reconciliation room: come back and own what you said

1. Every verifiable judgment in the analysis (sample: "a certain flight route will get pricier this year") goes into a reconciliation ledger: the exact wording, the evidence, and the check date.
2. On the check date, verify against real data. Only three outcomes exist: right, wrong, or not enough evidence. If wrong, admit it. Do not edit the original wording, do not stall.
3. Sync the result back to the page. Over time, the ledger's credibility rests on its reconciliation record, not on confident wording.

### The averages trap

When writing a "daily average spend", always state how many days the average divides by (sample: 30 calendar days in a month, or only the days with orders). The two methods differ a lot. A daily average with no day count stated is untrustworthy — delete it and recompute.

---

## Step 6: Build the space — one static page, nine tabs

The finished thing is a phone-first web page (in Muse it is called a "space"). The simpler the structure, the longer it lasts: one file, zero back-end.

### What it is, in plain words

A **static page** means a web page that is just files — no server, no database. You open it and it works. Moving it means moving the folder. That is the whole trick.

- **One single file holds everything.** One `index.html` carries all the content and data (the ledger data sits inside the page as JSON — JSON is just a plain-text way of storing lists and tables that both people and programs can read). A separate `assets/` folder holds the globe's library files and texture pictures.
- **The data is written into the page.** A ledger only gets a big update a few times a year, so there is no need for a back-end. Changing data means editing the JSON inside the page and publishing again.
- **Light and dark follow the system.** Two color sets follow the phone's appearance setting: cream background with gold accents in the day, deep-space background for looking at the globe at night.

### Page structure: nine tabs, no expanding cards

1. One fixed row of tabs at the bottom. Tap a tab to switch sections. Content never uses "tap a card to expand" — tab switching shows everything at a glance on a phone, while expanding cards are easy to tap by accident and easy to overlap.
2. Order the tabs as "globe first, ledger second": 3D Globe, Overview, Timeline, Trip Ledger, Reconciliation Room, Behavior Patterns, Taste Map, Predictions, Change Notes.
3. Keep one line of **caliber notes** pinned at the top of the home page: each platform's order-count rule and money rule, written out, so any reader can check at any time how this ledger was counted.
4. The **Change Notes** tab collects review feedback: each time you ask an AI to audit the page, put the issue list there (issue, severity, source), and record for each one whether it was fixed and how.

### What to tell the AI when you ask it to build

> "Build a single-file static web page with a bottom tab bar switching nine sections, using the JSON I give you. No back-end, no expanding cards. It must fit a phone held upright, with the main content visible on one screen."

Saying the shape in one sentence like that saves three rounds of rework.

### Show the design before building

Before the full build, ask the AI for a static preview first (a screenshot or a one-page sample) to confirm colors and layout, then build the whole site. An in-between product must never be delivered as finished — "it opens" and "it is done" are two different things.

**What done looks like:** you open the page on your phone, all nine tabs are there at the bottom, tapping each one shows its content, and no text overlaps or runs off the screen.

---

## Step 7: 3D globe, part 1 — make it spin

The globe is rendered with the open-source library globe.gl. This page is the most valuable page in the whole guide — we already stepped on every landmine here so you do not have to.

### Pitfall 1: a wrong version number makes the script 404

The page once pinned `globe.gl@2.41.12`, but 2.41.12 is the version number of a *different* library (three-globe). globe.gl never had that version — the request returned **404** (the internet's way of saying "that file does not exist here"), the globe never started, and the page showed no error, looking just like "still loading".

**Fix:** go to the library's official releases page and check which versions really exist (verified at the time: 2.46.2), and write that one.
**General rule:** never write any library's version number from memory. Check it live, then use a network probe after publishing to confirm the script returns 200, not 404.

### Pitfall 2: loading everything from a public CDN means one network hiccup gives you a black screen

**Fix:** download the library file (`globe.gl.min.js`) and both globe textures (surface picture and terrain picture) into `assets/` and load them locally. After that the page needs no internet at all — the globe spins offline.
**Exception:** the serif font file for titles is too big, so it may still come from a font CDN — but write a fallback: with no network it falls back to the system serif font and nothing breaks. Every exception like this must be declared in a code comment. Never leave a silent outside link.

### Pitfall 3: a device that cannot do WebGL takes the whole page down with it

**WebGL** is the browser's built-in 3D drawing ability. Some old phones do not have it.

1. Before starting the 3D globe, run a WebGL pre-check: try to create a WebGL context. If it fails, do not start the 3D globe.
2. If the pre-check fails, switch to a **flat star-map fallback**: lay the same surface picture flat, convert each city's latitude/longitude into flat coordinates, and keep every city tappable and every route drawn. Fewer features, zero lost content.
3. Principle: the globe is the front door of the home page, but it must never be the guard. If 3D fails, every other section still works. Never a whole blank page.

### Acceptance bar for this page

Refresh with the network off — the globe still spins. Open it on an old phone — either the 3D globe spins or the flat star map appears. Both count as passing. Only a black screen counts as failing.

---

## Step 8: 3D globe, part 2 — names, tap cards, slow replay

Spinning is only a pass. Being usable takes three things: names you can read, dots your finger can actually tap, and a replay you can follow.

### City names: use HTML labels, not canvas pictures

At first the library's built-in canvas labels drew the names — and every Chinese character came out as `??`, because the canvas default font has no Chinese letter shapes. (The same thing happens to any non-Latin script.) The fix is to use HTML element labels (the library's `htmlElements` feature): names are normal web text, drawn by the system font, so no script runs out of letter shapes.

- **Show names in ranks:** base cities get bigger gold names, ordinary cities smaller names, ghost cities purple names; the city you tap gets its name highlighted with a light background.
- **Labels never block touch:** set them so they cannot intercept taps — dragging the globe and tapping dots still work.
- **Hide names on the far side:** names on the back of the globe hide themselves, or you would see a pile of backwards text through the ball.
- **Replay and filters move the names too:** when the replay or a filter adds or removes dots, the names appear and disappear with them.

### Tap a city: a city card appears

Tapping any city dot (the flat fallback works the same way) opens a card below: city name, type, first year it lit up, stay length (using the exact wording from Step 4), and spend (with its caliber labeled and "verifiable from the ledger").
Dots are small on a phone and fingers miss, so also build a **city index list**: searchable, filterable by type, each row showing its stay length. Tapping a row opens the same card. If you cannot find a city, search the list first — do not spend minutes poking at the globe.

### Time globe: slow replay, one year per stop, with captions

1. One year slider plus a play button: from the first year to the last, cities light up in their `firstYear` order, and route lines appear in their arrival year.
2. **Go slow:** each step forward pauses about **2.6 seconds** (it was 1.1 seconds at first — too fast to see anything). Dragging the slider updates the result instantly.
3. **Caption every step:** one line of text under the replay bar reports "Up to YEAR · N cities lit" and names each newly lit city with its stay length (sample: "Harbor City · stayed 9 nights"). When the replay ends it stops at the full view, with a one-tap button back to "All years".

### Where the numbers come from

Replay and cards compute nothing new. Everything reads from the `cities.json` from Step 4. When the page and the ledger disagree, check the table first, then the page — reversing that order makes every fix messier.

---

## Step 9: Polish and effects — pretty, but each one must earn its place

The effects below come from the real built version. Rule: effects frame the data, never steal from it; low-end devices automatically get less.

| Effect | How it is done | Why it is there |
|--------|---------------|-----------------|
| Deep-space stars | About 130 tiny random stars in the background layer, CSS animation twinkling out of sync | The globe hangs in space instead of sitting on a blackboard |
| Atmosphere glow | A blue radial-gradient glow around the ball plus a dark edge | You see a planet at first glance, and it hides the texture's jagged edges |
| Latitude/longitude grid | The library's built-in graticules, turned on, low transparency | A reference while the globe turns, so it does not make you dizzy |
| Base breathing ring | A spreading pulse ring around each base dot, about one pulse every 2 seconds | You can spot "home" without reading a legend |
| Selected-city ripple | A white ring spreads outward once when you tap a city | You can see whether your tap actually landed |
| Flowing routes | Real trips: gold solid lines with a moving dashed flow; ghost trips: purple dashed lines, low transparency | Trips that really happened and trips that did not are obvious at a glance |
| Opening zoom-in | On entering the page, the camera slowly moves in from far away to the default view | Gives your eyes a "sit down" moment instead of a jump |
| Auto slow spin | Slow self-rotation when idle; pauses while you drag, resumes about 6 seconds after your hand stops | Alive when still, never fighting your hand |

### Limits on effects

- Animations use only CSS or the library's own features — no new libraries. Every extra outside link is one more 404 risk.
- On low-end phones, halve the star count and glow strength. If it stutters, cut effects first, never data dots.
- After any effect change, check it on a real phone. Smooth in a simulator does not mean smooth on a phone.

---

## Step 10: Acceptance — three gates before you call it done

The most expensive lesson in this project: the builder saying "done" does not mean it works on your phone. Acceptance has three gates and only three.

### Gate 1: automatic audit

Every publish leaves an audit with a timestamp: full-page screenshot, phone-size screenshot, page text, and a network request log.
Go through the network log one by one: are the library and textures all loading locally? Any 404? Any outside link still sneaking in?

### Gate 2: check it on your real phone

On your own phone, open the page and check all six:

1. The globe really spins.
2. City names show normally, not as `??`.
3. Tap any three cities — each card shows stay length and spend.
4. Press play — the replay is slow and the captions name each city's stay length.
5. Tap all nine bottom tabs, one by one — no overlapping layers, no blank pages.
6. Refresh once with the network off — the globe still spins (this proves the local files really work).

If any one of the six fails, report "not done — stuck at item N". Never say "basically done". There were several cases of "claimed fixed, still black on the real phone", and every one came from skipping this gate.

### Gate 3: spot-check the numbers

Pick three cities at random from the page and check their stay lengths and spends against `cities.json` and the order tables. Pick two totals from the overview and check them against the verification summaries. If anything disagrees, stop publishing and find out whether the table or the page is wrong.

### The delivery report format is fixed too

Every delivery says only four things: what changed, the audit result, the items still waiting for real-phone confirmation, and what was not done. Calling "update submitted" the same as "live" is a false report — submitting an update and the user actually opening it are two different things, with this whole page in between.

---

## Privacy: private version stays private

A ledger like this naturally holds nine years of a person: where they went, how much they spent, when they traveled. The better it works, the more carefully it must be shared.

### Two versions, kept apart

| Version | Rule |
|---------|------|
| Private version | Real data, for your eyes only. Never published, never linked to anyone. The link itself counts as private — anyone with the link can open it. |
| Demo version | For showing other people how it works: same structure, same effects, same interactions — all data swapped for invented samples. Cities get invented names (samples: "Harbor City", "Hillside College Town"), amounts are made-up numbers, dates keep only the year. Every sample must be obvious as a sample at first glance. |

### Zero-residue checklist (before publishing anything)

- Real names, birthdays, ID numbers, student IDs: zero.
- Real home addresses, real trip dates, real order numbers: zero.
- Real amounts, real city stay records: zero (swapped for labeled samples).
- Family, contacts, health, and money details: zero.
- Screenshots: check each one for account names, profile pictures, and notification-bar details.
- File names, page titles, and code comments: zero hidden real information.

**How to check:** export the demo version as plain text and search it for your real keywords, one by one. Zero hits is the only pass. Checking by eye will miss things.

### If something already leaked

First take the link down and change the address, then review which step missed it. Do not gamble on "probably nobody saw it" — take it down in minutes, not days.

---

## Pitfalls: symptom, cause, fix

Ten pitfalls, ordered by how often they show up. When something breaks, check this table first, then the chapters above.

| Symptom | Cause | Fix |
|---------|-------|-----|
| Globe is black, no error | Library version number is wrong, script 404s | Check the real version on the official releases page; probe the network for a 200 |
| Globe works sometimes, sometimes not | Library and textures load from a public CDN (a public file cupboard on the internet); the network is unstable | Download everything into `assets/` and load locally (Step 7) |
| City names show as `??` | Canvas labels have no letter shapes for the script | Switch to HTML element labels (Step 8) |
| Whole page blank on an old phone | WebGL unavailable and no fallback | WebGL pre-check + flat star-map fallback (Step 7) |
| Totals do not add up | Caliber changed halfway, or different calibers were added together | Go back to the caliber table; recompute in separate columns; correct mistakes in the open (Steps 0, 2, 5) |
| Orders keep growing | Batches overlapped and re-read the same page | Dedupe by order number, keep a deletion log (Step 3) |
| One city looks far too expensive | A bundled package price was stuffed into a single city | Whole-trip prices stay whole-trip, labeled "not split" (Step 4) |
| Daily average gets questioned | The day count was never written down | State the day count and recompute (Step 5) |
| Replay is too fast to follow | Each step pauses too briefly (it was 1.1 seconds) | Pause about 2.6 seconds per step, with captions (Step 8) |
| Numbers doubled after importing statements | The payment dashboard only takes CSV; a PDF was used and its order numbers are shortened, so the overlap was counted twice | Import only the missing date range; check order numbers for duplicates first (see appendix below) |

### Appendix: topping up payment statements the right way

If you also feed payment-app statements into a finance dashboard: export **CSV** first. If you only have a PDF, check whether the dashboard accepts it — usually it does not. Statement PDFs often print shortened order numbers (for example, only the first 24 digits of a 28-digit ID), so never import a whole overlapping range: take only the date range the dashboard is missing, top it up, and report "added N entries, 0 duplicates, data now reaches DATE". Sort categories roughly by shop-name keywords; fix wrong categories one by one later. Do not chase a perfect first import.

---

## Paste-ready prompts

Replace the square brackets with your situation and paste the whole block to your AI assistant. The wording is identical for Muse and Codex — no need to write it twice.

### Prompt 1 — Set the caliber

> I want to organize all orders from [platform name]. Do not count anything yet. First tell me: what order statuses does this platform have, and what amount fields? Then confirm with me which status counts as successful and which amount field to take. Write the conclusion in the decision log, with the date and the reason.

### Prompt 2 — Collect in batches

> Collect [platform name] orders in batches of at most 5 pages: save each batch's raw text to a file first (file name carries the page range), then report this batch's order count and the running total. Keep only counts and the cursor in chat, no raw text. If interrupted, resume from the cursor — do not start over.

### Prompt 3 — Verify

> Using a script, recompute every platform's order count and amount from the order tables in data/, split by caliber, and compare line by line against the hand-written summaries. List duplicate order numbers for me to confirm before deleting. Collect unknown amounts, missing dates, and uncollected orders into a gaps list. A one-cent difference needs a reason.

### Prompt 4 — Fuse into cities

> Group the travel orders into trips by time window, then build the city table cities.json with fields: name, latitude/longitude, type (base / visited / ghost), first year, stay (hotel nights added up; write "to be confirmed" when it cannot be computed), spend (same-city hotels + flights + local spending, with the caliber labeled). Package trips stay whole-trip. Never split them by force.

### Prompt 5 — Build the space and the globe

> Using the JSON I give you, build a single-file static web page: a bottom tab bar with nine sections, no expanding cards. For the 3D globe use globe.gl — first check the official releases page for a version that really exists, then download the library file and the globe textures into assets/ and load them locally. Before starting the globe, run a WebGL pre-check; if it fails, switch to the flat star-map fallback. Use HTML labels for city names, not canvas labels. Tapping a city opens a card (stay + spend). Time replay pauses 2.6 seconds per step, with captions naming each city's stay length.

### Prompt 6 — Acceptance

> After publishing, give me an audit: full-page screenshot, phone-size screenshot, and the network request log. Check each item: no script 404s, all resources local, city names normal. Finish with a "still needs real-phone confirmation" list. Anything not verified on my phone must not be called "done".

---

## Final checklist and upkeep

Tick every box before delivery. One empty box means it is not finished.

### Data

- [ ] Caliber table is complete for all five platforms; the decision log has dates and reasons
- [ ] Every batch of raw text is saved on disk, file names carry page ranges
- [ ] Script recomputation matches the hand-written summaries line by line; differences have reasons
- [ ] Duplicate deletions are logged; the gaps list ships with the results
- [ ] Every city's number traces back to the order table
- [ ] Package trips are recorded whole-trip only; daily averages state their day count
- [ ] Every verifiable judgment has a check date registered

### Page

- [ ] Library version checked against a version that really exists; all resources local, zero 404s
- [ ] WebGL pre-check and flat fallback tested once for real
- [ ] City names are HTML labels — on a real phone they are not `??`
- [ ] Tapping a city opens a card; stay and spend show their caliber labels
- [ ] Replay is slow and captioned; all nine tabs tapped through
- [ ] All six real-phone acceptance checks passed (Step 10)

### Privacy

- [ ] Private version never published, link never sent out
- [ ] Demo version is all invented sample data; keyword search returns zero hits

### How to maintain it

No rebuild needed. When a new year of orders arrives, collect them with the same Step 1 rules: same caliber, same fields, same verification. Then update only the JSON data inside the page and the city table. New cities get latitude/longitude and a first year; the globe and the replay grow by a year on their own. Check the reconciliation room on its check dates — when a date arrives, verify and own the result. The value of this ledger is not how flashy it is. It is that every year is measured with the same ruler. Keep the ruler unchanged, and nine years can be compared.

**One last line.** The whole guide looks long, but its core is four sentences: decide the rules first, save small batches to disk, verify everything with scripts, and only the real phone counts as done. Guard those four, and the rest is practice.

---

## What is in this repo

```text
nine-year-ledger/
├── README.md                      # This tutorial
├── LICENSE                        # MIT License
├── demo-data/
│   ├── fused-data.demo.json       # Sample fused data (same fields as the real thing, all invented)
│   └── cities.demo.json           # Sample city table: 12 invented cities, 5 route lines
└── scripts/
    ├── aggregate.py               # Generic aggregation script (reads data/, writes fused data)
    └── bill-pdf-parsing.md        # How to parse statement PDFs, and the shortened-order-number trap
```

## License

MIT License — see [LICENSE](LICENSE). Copyright (c) 2026 MuchanAI.
