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
| M6 | Compliance work | tasks, proofs, approvals, dashboard ranking, FS next steps, TDS / ITR proof checks |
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
