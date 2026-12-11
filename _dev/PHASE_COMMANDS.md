# Phase commands

Give these to Claude one at a time, in order. Paste the whole block of one phase. Start the next phase only after the
reply says COMPLETE with the test count.

Every command starts with the same opening (already included in each block):

> Read `/rules.md` and `_dev/ROADMAP.md` first. This prompt is COMPLETE only when it is executed fully, every error is fixed
> at once, `_dev/check.sh` prints COMPLETE after the last change, and it is deployed. If even one is missing, start your reply
> with "INCOMPLETE — <what is missing>" and keep working. New rule = new test. No client data anywhere in the repository.

---

## Phase 0 — gate, private repo, list of features, baseline

```
Read /rules.md and _dev/ROADMAP.md first. This prompt is COMPLETE only when it is executed fully, every error is fixed at
once, _dev/check.sh prints COMPLETE after the last change, and it is deployed. If even one is missing, start your reply with
"INCOMPLETE — <what is missing>" and keep working. New rule = new test. No client data anywhere in the repository.

Phase 0:
1. Make _dev/check.sh the only gate and make it pass: repo copy of the suite (_dev/tests_rules.js) runs, Python tests in
   _dev/tests are each fixed or deleted (list which), stale _dev/modules copies regenerated or removed.
2. Run the leak guard over all files and full git history; fix anything found (scrub history if needed).
3. Write _dev/FEATURES.md: every feature with its function names (Compliance and Accounts), so nothing is rebuilt.
4. Save a private baseline (outside the repo): TB, P&L, BS and per-item stock for each state and all states, Apr to last
   month, from the current data files.
5. Tell me in Hindi, with steps, how to make the GitHub repository private (check my plan first) or the alternative.
```

## Phase 1 — Tally sync complete and safe

```
Read /rules.md and _dev/ROADMAP.md first. This prompt is COMPLETE only when it is executed fully, every error is fixed at
once, _dev/check.sh prints COMPLETE after the last change, and it is deployed. If even one is missing, start your reply with
"INCOMPLETE — <what is missing>" and keep working. New rule = new test. No client data anywhere in the repository.

Phase 1 (ROADMAP M1 + M9.1), using the latest data files I send:
1. From the raw Tally sample find where Tally keeps the e-way bill number and every other invoice field; bring them on the
   normal sync path for every voucher.
2. Prove per month: our voucher count = Tally Day Book count (without cancelled / optional); IRN and e-way present on 100%
   of invoices that have them in Tally.
3. Deleted and altered vouchers in Tally handled and tested; link self-correction tested with one company per FY.
4. Tally-linked books are pull-only; nothing is pushed to Tally without my explicit click — test it.
5. One sync health line I can read (last run, months complete, fields missing, vouchers held back and why).
6. Hindi steps for installing the auto-sync agent on my PC.
```

## Phase 2 — Income-tax Act 2025 and notice rules (data only)

```
Read /rules.md and _dev/ROADMAP.md first. This prompt is COMPLETE only when it is executed fully, every error is fixed at
once, _dev/check.sh prints COMPLETE after the last change, and it is deployed. If even one is missing, start your reply with
"INCOMPLETE — <what is missing>" and keep working. New rule = new test. No client data anywhere in the repository.

Phase 2 (ROADMAP M5.1 + M7.1):
1. Research (official sources) and build a table: Income-tax Act 1961 section ↔ Income-tax Act 2025 section for every
   section the app uses (notices, advance tax, TDS, penalties, appeals, interest).
2. Notice rules keyed by Act + section + form + tax year; a notice is matched by the Act it cites and the year it covers.
3. Advance tax screen and TDS screens use the right Act's section names and numbers.
4. Synthetic sample notices for both Acts in tests: Act, section, form, tax year and deadline extracted exactly.
```

## Phase 3 — private Tally comparison (the measuring stick)

```
Read /rules.md and _dev/ROADMAP.md first. This prompt is COMPLETE only when it is executed fully, every error is fixed at
once, _dev/check.sh prints COMPLETE after the last change, and it is deployed. If even one is missing, start your reply with
"INCOMPLETE — <what is missing>" and keep working. New rule = new test. No client data anywhere in the repository.

Phase 3 (ROADMAP M3.1):
1. Tell me exactly which Tally reports to export (TB, P&L, BS, Stock Summary per state, Apr to last month) and how.
2. Build a private comparison (outside the repo): ledger by ledger, item by item, ours vs Tally, with every difference
   listed and its cause. Tally figures are used only to verify, never in our calculation.
3. Add the comparison to check.sh as an optional private step (runs when the Tally files are set).
4. Report: how many ledgers / items match within ₹1, and the cause of each difference.
```

## Phase 4 — inventory: one cost per item everywhere

```
Read /rules.md and _dev/ROADMAP.md first. This prompt is COMPLETE only when it is executed fully, every error is fixed at
once, _dev/check.sh prints COMPLETE after the last change, and it is deployed. If even one is missing, start your reply with
"INCOMPLETE — <what is missing>" and keep working. New rule = new test. No client data anywhere in the repository.

Phase 4 (ROADMAP M2), one rule at a time, comparing with the Phase 0 baseline and the Phase 3 Tally files after each:
1. One cost per item = the item's costing method in Tally; batch value only for display.
2. Same cost in closing stock, item-wise GP, pricing, MIS and the all-states view.
3. FIFO layers with returns and earlier-year layers; branch transfers same value both sides; stock journal / manufacturing.
4. Costing method and opening batches read for all items.
5. Done when every item's closing qty and value = Tally Stock Summary (±₹1) and item-wise GP total = P&L GP (±₹1).
```

## Phase 5 — reports and GST

```
Read /rules.md and _dev/ROADMAP.md first. This prompt is COMPLETE only when it is executed fully, every error is fixed at
once, _dev/check.sh prints COMPLETE after the last change, and it is deployed. If even one is missing, start your reply with
"INCOMPLETE — <what is missing>" and keep working. New rule = new test. No client data anywhere in the repository.

Phase 5 (ROADMAP M3 rest + M4):
1. Every TB ledger and every P&L / BS total, each state and all states, within ₹1 of Tally; opening and branch differences zero.
2. For one closed month per state: R1 / 3B from books = filed returns and zero red GST checks; each check opens its voucher.
3. E-invoice and e-way lists vs books; place-of-supply guesses shown for confirmation; 2B follow-up; GSTR-9 figures.
```

## Phase 6 — tax, compliance flow, notices

```
Read /rules.md and _dev/ROADMAP.md first. This prompt is COMPLETE only when it is executed fully, every error is fixed at
once, _dev/check.sh prints COMPLETE after the last change, and it is deployed. If even one is missing, start your reply with
"INCOMPLETE — <what is missing>" and keep working. New rule = new test. No client data anywhere in the repository.

Phase 6 (ROADMAP M5 rest + M6 + M7 rest):
1. Advance tax with tax adjustments line by line; TDS books vs returns, interest; 43B(h) MSME dues; tax-audit test.
2. Dashboard weights written down and checked against 20 cases I rank; FS PDFs from Accounts into the FS task;
   TDS / ITR proof checks.
3. Notices: OCR for scanned PDFs; each notice tracked as a case with hearings, replies and appeal limits.
```

## Phase 7 — platform and books integrity

```
Read /rules.md and _dev/ROADMAP.md first. This prompt is COMPLETE only when it is executed fully, every error is fixed at
once, _dev/check.sh prints COMPLETE after the last change, and it is deployed. If even one is missing, start your reply with
"INCOMPLETE — <what is missing>" and keep working. New rule = new test. No client data anywhere in the repository.

Phase 7 (ROADMAP M8 rest + M9 rest):
1. Firestore rules tests (emulator) in the gate; backup and restore of one firm (same TB after restore); delete a firm's data.
2. Audit trail of every edit / delete in the app; period lock and year-end close.
3. Split _dev/index.html into modules with a build step — only after Phases 0 and 3, proving every figure is unchanged.
```
