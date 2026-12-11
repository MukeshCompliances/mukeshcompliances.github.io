# Roadmap — Compliance + Accounts app (v2, 11 Dec 2026)

Owner: Mukesh. App source: `_dev/index.html` (built to `/index.html`). Every change follows `/rules.md`.
v2 = v1 reviewed by a separate Claude reviewer against the code; its findings are folded in (marked ★).
This file must never contain client names, GSTINs, PANs, amounts or invoice numbers — the repository is public.

**Owner's rule:** every figure is calculated from synced vouchers and masters. Tally's own reports are used **only to
verify** our figures (kept privately, outside the repository), never to replace them.

---

## Module map

| # | Module | Covers |
|---|--------|--------|
| M0 | Engineering base | rules.md, one gate (`_dev/check.sh`), leak guard, list of what already exists, baseline figures |
| M1 | Tally sync | linking, full voucher fields, masters, deletions / alterations, speed, auto-sync agent, health signal |
| M2 | Inventory & batch | quantity, one cost per item everywhere, returns, batches, godowns, transfers, manufacturing |
| M3 | Books & reports | TB, P&L, BS, ledgers, day book, period, all-states view, print / export, Tally comparison |
| M4 | GST | R1 / 3B from books, checks, GSTIN, e-invoice / e-way, 2B, filed returns, annual return |
| M5 | Income tax & TDS | Income-tax Act 2025 mapping ★, advance tax, TDS, 43B(h) ★, tax audit test |
| M6 | Compliance work | see **Part B — Compliance** below (C1–C8) |
| M7 | Notices | PDF reading, rules by Act + section + form, deadlines, cases, drafts, OCR |
| M8 | Platform & security | private repo ★, Firestore rules tests ★, backups, firm data deletion, privacy (DPDP), size of the file |
| M9 | Books integrity ★ | pull-only for Tally books (`tlPush`), audit trail of edits, period lock / year-end close, deletions |

### ★ Already built — do not rebuild (check before starting any item)
GSTR-2B reconciliation (`bkG2bParse`, `bkG2bRecon`), bank reconciliation (`bkBrsHtml`), fixed-asset register (`bkFa*`),
TDS pages and 26Q data (`bkTdsPage`, `bkTdsData`), 16(4) / Rule 37 checks, filed GSTR-1 reconciliation (`bkR1f*`),
cost-centre report, month-wise columns, consolidation of states, Tally push of app entries (`tlPush`).
Phase 0 produces the full list (`_dev/FEATURES.md`).

---

## M0 Engineering base
Gaps
1. One gate: `_dev/check.sh` — syntax, build, full test suite, leak guard over files **and git history**, no attribution lines.
   (Added in v2; it needs the private data files and the private leak-pattern file through env variables.)
2. ★ The suite that actually runs must be the repo copy (`_dev/tests_rules.js`); without data files `check.sh` stops with
   "INCOMPLETE: data file not set" instead of crashing.
3. Python tests in `_dev/tests/`: fix or delete each (no silent stale tests).
4. `_dev/modules/*.js` copies are stale: regenerate from markers or remove.
5. ★ `_dev/FEATURES.md` — list of every feature with the function names, so no item is rebuilt.
6. ★ Baseline: save today's TB / P&L / BS / stock per item per state (private, outside repo) so every later change shows
   exactly what moved.
Done when: `check.sh` prints COMPLETE on a clean checkout with the private files set; FEATURES.md and baseline exist.

## M1 Tally sync
Gaps
1. E-way bill on all invoices. ★ First hypothesis: only the newest invoice gets it because the raw sample / Day Book full fetch
   brings it and the normal path drops it — prove with the raw sample, then fix the normal path.
2. Link self-correction (`tlFixLink`) checked with several companies of one GSTIN (one per FY).
3. Which Tally company feeds which year when Tally keeps one company per FY.
4. ★ Deleted and altered vouchers in Tally: tested against Tally (`v.del`, alter id), never silent.
5. Auto-sync agent installed on the owner's PC, with Hindi steps.
6. One health signal the owner can read: last run, months complete, fields missing, vouchers held back and why.
Done when (★ measurable): per month, voucher count = Tally Day Book count (without cancelled / optional); IRN on 100% of
invoices that have one in Tally's e-invoice report; e-way number on 100% of those in Tally's e-way register.

## M2 Inventory & batch  (★ only after the M0 baseline exists)
Gaps
1. One cost per item = the costing method on that item in Tally ("Default" = average). Batch-wise value only for display.
2. ★ The same cost everywhere: closing stock, item-wise GP / pricing (`bkCostMap` uses average today), MIS, and the
   all-states view (`bkReport` costing wrapper returns early when `bk.cons`).
3. ★ FIFO layers include returns (credit / debit notes) and layers from earlier years, not only the opening rate.
4. Costing method missing on most items of one state — read from Tally masters.
5. Opening batch allocations for all items.
6. Branch transfer: same quantity and value out of one state and into the other.
7. Stock journal / manufacturing (consumption → production) cost; alternate units; godown-wise value.
Done when (★): every item's closing qty and value on the test date = Tally Stock Summary (private verify file, ±₹1);
item-wise GP total = P&L GP (±₹1); all-states stock = sum of states under the same costing; tests include a FIFO item, a
batch item, a return and a transfer.

## M3 Books & reports
Gaps
1. ★ Private Tally comparison: TB, P&L, BS, Stock Summary exported from Tally per state, compared ledger by ledger.
2. All-states view: opening difference and branch-account difference must be zero when both states sync from the right companies.
3. Carry-forward across years checked against Tally openings.
Done when (★): for each state and all states, every TB ledger and every P&L / BS total, Apr–Nov, within ₹1 of the private
Tally export; unexplained differences = 0.

## M4 GST
Gaps
1. E-invoice list and e-way list vs books (missing / cancelled IRN) — after M1.
2. Place-of-supply guessed from narration shown as a "please confirm" list, not silent.
3. 2B: use the existing reconciliation; add month-by-month follow-up of mismatches.
4. Annual return (GSTR-9 / 9C) figures from books.
Done when (★): for one closed month per state, R1 / 3B from books = filed returns **and** zero red GST checks; every check
row opens its voucher.

## M5 Income tax & TDS  (★ the Act 2025 step comes early — see Phase 2)
Gaps
1. ★ Income-tax Act 2025 (in force 1 Apr 2026): table old ↔ new sections; a notice is matched by the Act it cites and the
   tax year it covers — not by the notice date.
2. Advance tax under the right Act, with tax adjustments (book vs tax depreciation, disallowances) shown line by line.
3. TDS: books vs 26Q / 24Q, late deduction / payment interest, thresholds; TDS interest feeding advance tax.
4. ★ 43B(h): unpaid MSME supplier dues beyond the agreed / 45 days, flagged from books.
5. Tax-audit applicability reviewed against current law.
Done when: advance-tax screen shows each adjustment and the four instalments, equal to a hand computation in a test.

## M6 Compliance work
Gaps
1. Dashboard weights written down; ★ for 20 sample cases ranked by the owner, at least 8 of the top 10 match.
2. FS: BS / P&L PDF from Accounts straight into the FS task parts.
3. TDS and ITR proof checks, same as the GST check.

## M7 Notices
Gaps
1. ★ Rules keyed by Act (1961 / 2025) + section + form + tax year.
2. Scanned PDFs: OCR path.
3. Notice as a case: steps, hearings, replies, appeal limits.
Done when (★): synthetic notices (one per rule, both Acts) give Act, section, form, tax year and deadline exactly.

## M8 Platform & security  (★ the private-repo step moves to Phase 0)
Gaps
1. ★ Repository private (owner checks his GitHub plan) or hosting moved; history already scrubbed — re-check with the gate.
2. ★ Firestore rules tested with the emulator in the gate.
3. Backups and restore of one firm; deleting a firm's data; privacy policy before DPDP duties start; bulk client import;
   DSC register; alert for new requests (HANDOVER §7).
4. Split of the 2 MB file into modules — ★ only after M0 baseline and M3 comparison exist, so behaviour is provably unchanged.
Done when (★): repo private; leak guard over full history = 0; rules tests pass; restore of one firm gives the same TB.

## M9 Books integrity ★
Gaps
1. Tally-linked books are pull-only by default; `tlPush` only on an explicit owner action; test that nothing is pushed by accident.
2. Audit trail of every edit / delete made in the app (who, when, before / after) — Companies (Accounts) Rules, rule 3(1).
3. Period lock and year-end close.
4. Deletions in the app vs in Tally: one clear rule, tested.
Done when: edit log visible per voucher; locked period refuses edits; push never happens without the owner's click.

---

## Phases

| Phase | Work | Why here |
|-------|------|----------|
| 0 | M0 + M8.1 (private repo, leak check of history) + FEATURES.md + baseline | nothing is trustworthy without the gate; the repo is public now |
| 1 | M1 sync completeness + M9.1 pull-only | every figure depends on it |
| 2 | M5.1 Act 2025 table + M7.1 notice rules by Act (data only) | the Act is already in force; notices and the Dec instalment need it |
| 3 | M3.1 private Tally comparison | measuring stick before changing stock |
| 4 | M2 inventory one-cost rule | biggest error source; now measurable |
| 5 | M3 rest + M4 GST | reports and returns from correct books |
| 6 | M5 rest + M6 + M7 rest | tax, compliance flow, notices |
| 7 | M8 rest + M9 rest | backups, rules tests, audit trail, lock, file split |

The command (prompt) for each phase is in `_dev/PHASE_COMMANDS.md`.

---

# Part B — Compliance (the practice's daily work)  — v2, reviewed by a separate Claude (★ = from the review)

**Already built — extend, do not rebuild:** clients and auto-generated compliances (`generate`, `bizGenerate`), timing (`tm`),
proof reading (`pdfFacts`, `periodFacts`, `idRow` read GSTIN / PAN / TAN / CIN / LLPIN / Udyam / ARN / tax year;
`FORM_PAT` knows only GST forms today), GSTR-1 / 3B figure reading (`grParse1`, `grParse3B`), GST payment (`grParsePay`),
TDS check (`tr`: `trParseChallan`, `trParseCert`), advance-tax working (`at`), FS checker (`fs`), manuals + error helper
(`mn`), question bank (`kb`), per-entry history (`log`), vault log (`vLogAct`), trash, roles, approvals, dashboard ranking.
TDS / TCS return and certificate names already switch to the Income-tax Act 2025 forms from FY 2026-27 in `generate()`.

| # | Module | What it must do |
|---|--------|-----------------|
| C0 ★ | Fixes first | known generator bugs and missing statutory forms / entity types |
| C1 | Clients & applicability | right compliances for every client, re-checked from books; data-quality panel ★ |
| C2 | Due dates & law changes | dated source for every code; extensions only after the owner confirms ★ |
| C3 | Proofs (every return) | extend `FORM_PAT` / `pdfFacts` to every return type ★ |
| C4 | Return checks | TDS (extend `tr`) → ITR (new) **first** ★, then ROC, PF / ESI, PT / LWF |
| C5 | Team & workload | audit log built on `log` / `vLogAct` ★, workload view, reminders |
| C6 | End-client side ★ | paper requests to clients, WhatsApp / email reminders, end-client portal (later) |
| C7 | Registers | DSC expiry ★ (moved up), licences, insurance, vault reminders |
| C8 | Billing | later |

## C0 Fixes first ★
1. `ADT-1` is marked once but created every year inside the yearly loop.
2. A client with IEC + LUT + export activity gets two entries for the same LUT (`LUT` and `RFD-11`).
3. Missing forms in the generator: Form 3CEB (transfer-pricing flag `p.tp` exists, no entry), SFT (61A), 15CA / 15CB,
   26QB / 26QC / 26QE for individuals, ITR-U and belated / revised ITR, Form 67, regime option form (names as per Act 2025
   — to confirm from official sources).
4. ROC: INC-20A, MGT-14, BEN-2, CSR-2, PAS-6 (public companies); AOC-4 / MGT-7 from the client's real AGM date.
5. GST: CMP-02 and QRMP option windows; e-invoice / e-way / 194Q applicability.
6. Entity types missing: trust, society, Section 8 company, AOP → 10B / 10BB, 12A / 80G renewals.
7. `ITR` and `TAR` entry names under the Act 2025 (TDS / TCS names already done).
Done when: one test per item above; `ADT-1` appears once per client; no duplicate LUT entry.

## C1 Clients & applicability
1. Bulk add clients from Excel.
2. Applicability from books: turnover → e-invoice, GSTR-9 / 9C, tax audit (44AB), 194Q / TCS; employees → PF / ESI / PT;
   shown as "new compliance applies from <month>".
3. Remaining states' PT / LWF rules; PT dates still marked "(confirm date)" confirmed with sources.
4. ★ Data-quality panel: client without PAN; TAN but no TDS flags; duplicate clients; GSTIN whose PAN differs from the
   client's PAN; entries with nobody assigned.
Done when (★): fixtures for all entity types × at least 3 states give exactly the hand-checked codes and due dates;
the data-quality panel catches each seeded error in a test.

## C2 Due dates & law changes
1. One due-date table: every code `generate()` and `bizGenerate()` can produce, each with notification / circular number and date.
2. ★ An extension moves dates only after the owner confirms it; only matching, not-yet-filed entries move; old date kept in history.
3. Daily law updates reach the site too.
Done when (★): every code has a dated source row; an extension test moves exactly the matching unfiled entries.

## C3 Proofs for every return
1. ★ Extend `FORM_PAT` and `pdfFacts` (not new readers) to: TDS return (FVU / 27A / TRACES status), ITR-V / ITR ack,
   tax-audit ack, AOC-4 / MGT-7 / DIR-3 / DPT-3 / MSME-1 SRNs, PF ECR / challan, ESI challan, PT / LWF receipts,
   CMP-08, GSTR-9 / 9C — at least 15 forms.
2. Bulk upload of old proofs with auto-matching.
3. ★ Scanned proofs: on-device OCR only (no paid Claude key on the site).
Done when (★): each form passes on a synthetic sample in tests **and** on one real sample checked by the owner (never committed).

## C4 Return checks — TDS then ITR first ★ (as agreed on 17 Nov; belated / revised ITR deadlines are near)
1. TDS: working ↔ return ↔ challans ↔ books TDS ledgers; 201(1A), 234E, 206AA / 206AB, short rate, TRACES defaults.
2. ITR: ITR vs 26AS / AIS / TIS vs books; 234A / B / C, 234F, 44AB, loss carry-forward, 43B(h), 40(a)(ia).
3. ROC: FS from Accounts (Schedule III), AOC-4 / MGT-7 figures vs FS. 4. PF / ESI / PT challans vs salary ledgers.
5. ★ GSTR-2B result (`bkG2bRecon`) linked to the GSTR-3B entry.
Done when (★): TDS — 6 seeded errors (late deposit, short rate, 206AB, 234E, missing challan, section mismatch) all caught,
0 false flags on a clean file; ITR — the same with its own seeded errors.

## C5 Team & workload
1. ★ App-wide audit log built on `log` / `vLogAct`; a junior cannot edit or delete a log row.
2. Workload / calendar per person; overdue per person. 3. Reminders (in app; email / WhatsApp later). 4. Timesheets (later).
Done when: every create / edit / delete / file / approve writes a log row (tests); demo self-check stays 47 ok · 1 to check · 0 problems.

## C6 End-client side ★
1. "Waiting for client papers" → a request with the list of papers, sent as WhatsApp text, tracked till received.
2. End-client portal (the practice's clients log in) — later; different from the firm-branded login pages built on 23 Nov.
Done when: a request shows sent / partly received / received, and an overdue request appears in "close these first".

## C7 Registers
1. ★ DSC register with expiry reminders (moved up). 2. Licence / insurance / vault reminders in "close these first".
Done when: a DSC expiring within 30 days appears in "close these first" (test).

## C8 Billing (later)
Done when: fee per client and service → invoice → dues list, with a test.

## Compliance phases (one at a time; alongside the accounts phases)

| Phase | Work |
|-------|------|
| C-1 | C4.1 TDS check finished + C0 fixes 1–2 |
| C-2 | C4.2 ITR check |
| C-3 | C7.1 DSC register + C5.1 audit log + C1.4 data-quality panel |
| C-4 | C2 due-date table with sources (owner-confirmed extensions) + C0 rest (missing forms, entity types, ITR / TAR names) |
| C-5 | C3 proofs for every return + C1 applicability from books + bulk client import |
| C-6 | C4.3–5 (ROC, PF / ESI / PT, 2B ↔ 3B) + C5 rest + C6 |
| C-7 | C8 billing |
