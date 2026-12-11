# Phase commands

## Kaise use karein (owner ke liye)

1. Claude mein **naya chat** kholein aur is repository (mukeshcompliances.github.io) ko chat se jodein.
2. App se dono states ki **Data file** download karke chat mein daalein (har chat mein; yeh GitHub par nahi jaati).
3. Neeche **status table** mein jo phase "agla" hai, uska poora grey dibba copy karke bhej dein. Phase ko jis cheez ki
   zaroorat hai (TDS files, Tally export…), woh bhi saath daalein.
4. Jawab ki pehli line: **COMPLETE + test ginti** → phase poora. **INCOMPLETE** → likhein "baaki poora karo".
5. Site / app par khud ek nazar daalein, phir agla phase. Ek waqt mein ek hi phase.
6. Naya kaam yaad aaye → Claude se kahein "ise roadmap mein jodo".

## Status (Claude updates this row after each COMPLETE phase)

| Kram | Phase | Status | Date | Tests |
|------|-------|--------|------|-------|
| 1 | Phase 0 — gate, private repo, features list, baseline | **agla** | | |
| 2 | C-1 — TDS check + 2 generator fixes | baaki | | |
| 3 | Phase 1 — Tally sync complete | baaki | | |
| 4 | C-2 — ITR check | baaki | | |
| 5 | Phase 2 — Income-tax Act 2025 + notice rules | baaki | | |
| 6 | C-3 — DSC, audit log, data-quality panel | baaki | | |
| 7 | Phase 3 — private Tally comparison | baaki | | |
| 8 | Phase 4 — inventory one cost | baaki | | |
| 9 | C-4 — due dates + missing forms | baaki | | |
| 10 | Phase 5 — reports + GST | baaki | | |
| 11 | C-5 — proofs for every return | baaki | | |
| 12 | Phase 6 — tax, compliance flow, notices | baaki | | |
| 13 | C-6 — ROC / PF / PT checks, workload, client papers | baaki | | |
| 14 | Phase 7 — platform, books integrity | baaki | | |
| 15 | C-7 — billing | baaki | | |

---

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

---

# Compliance phase commands (Part B)

Run one at a time, alongside the accounts phases. Same opening and same COMPLETE rule.

## C-1 — TDS check finished + two generator fixes

```
Read /rules.md and _dev/ROADMAP.md first. This prompt is COMPLETE only when it is executed fully, every error is fixed at
once, _dev/check.sh prints COMPLETE after the last change, and it is deployed. If even one is missing, start your reply with
"INCOMPLETE — <what is missing>" and keep working. New rule = new test. No client data anywhere in the repository.

Phase C-1 (ROADMAP C4.1 + C0.1–2):
1. Finish the TDS check in the existing tr module: working <-> return <-> challans <-> books TDS ledgers; 201(1A), 234E,
   206AA / 206AB, short rate, TRACES defaults. Ask me for one real client's TDS files; never commit them.
2. Tests: 6 seeded errors (late deposit, short rate, 206AB, 234E, missing challan, section mismatch) all caught; 0 false
   flags on a clean file.
3. Fix: ADT-1 created every year; duplicate LUT / RFD-11 entries. One test each.
```

## C-2 — ITR check

```
Read /rules.md and _dev/ROADMAP.md first. This prompt is COMPLETE only when it is executed fully, every error is fixed at
once, _dev/check.sh prints COMPLETE after the last change, and it is deployed. If even one is missing, start your reply with
"INCOMPLETE — <what is missing>" and keep working. New rule = new test. No client data anywhere in the repository.

Phase C-2 (ROADMAP C4.2):
1. New ITR check: ITR (JSON / PDF) vs 26AS / AIS / TIS vs books; 234A / B / C, 234F, 44AB, loss carry-forward, 43B(h),
   40(a)(ia); tax year naming under the Income-tax Act 2025. Reuse the advance-tax (at) module.
2. Ask me for one real client's ITR files; never commit them. Synthetic samples in tests with seeded errors, all caught,
   0 false flags on a clean file.
```

## C-3 — DSC register, audit log, data-quality panel

```
Read /rules.md and _dev/ROADMAP.md first. This prompt is COMPLETE only when it is executed fully, every error is fixed at
once, _dev/check.sh prints COMPLETE after the last change, and it is deployed. If even one is missing, start your reply with
"INCOMPLETE — <what is missing>" and keep working. New rule = new test. No client data anywhere in the repository.

Phase C-3 (ROADMAP C7.1 + C5.1 + C1.4):
1. DSC register with expiry; DSC expiring within 30 days appears in "close these first".
2. App-wide audit log built on the existing log() and vLogAct; a junior cannot edit or delete a log row.
3. Data-quality panel: client without PAN, TAN without TDS flags, duplicate clients, GSTIN PAN different from client PAN,
   entries with nobody assigned. Each seeded error caught in a test.
4. If Firebase rules must change, give me the whole rules text once, with steps.
```

## C-4 — due-date table and missing forms

```
Read /rules.md and _dev/ROADMAP.md first. This prompt is COMPLETE only when it is executed fully, every error is fixed at
once, _dev/check.sh prints COMPLETE after the last change, and it is deployed. If even one is missing, start your reply with
"INCOMPLETE — <what is missing>" and keep working. New rule = new test. No client data anywhere in the repository.

Phase C-4 (ROADMAP C2 + C0.3–7):
1. Due-date table: every code generate() and bizGenerate() can produce, each with notification / circular number and date
   (official sources). Extensions move dates only after my confirmation, only unfiled matching entries, old date kept.
2. Add missing forms and entity types (3CEB, SFT, 15CA/CB, 26QB/QC/QE, ITR-U, belated / revised ITR, Form 67, regime form;
   INC-20A, MGT-14, BEN-2, CSR-2, PAS-6, AOC-4 / MGT-7 from AGM date; CMP-02, QRMP; trust / society / Section 8 / AOP with
   10B / 10BB, 12A / 80G), names as per the Income-tax Act 2025 where it applies. Test per entity type x 3 states.
```

## C-5 — proofs for every return + applicability from books

```
Read /rules.md and _dev/ROADMAP.md first. This prompt is COMPLETE only when it is executed fully, every error is fixed at
once, _dev/check.sh prints COMPLETE after the last change, and it is deployed. If even one is missing, start your reply with
"INCOMPLETE — <what is missing>" and keep working. New rule = new test. No client data anywhere in the repository.

Phase C-5 (ROADMAP C3 + C1.1–3):
1. Extend FORM_PAT / pdfFacts to at least 15 more forms (list in ROADMAP C3); synthetic sample test for each, and one real
   sample per form checked by me (not committed). Bulk upload of old proofs with auto-matching. On-device OCR for scans.
2. Applicability from books (turnover / employees) shown as "applies from <month>"; bulk client import from Excel;
   remaining states' PT / LWF with sources.
```

## C-6 — ROC / PF / PT checks, workload, client papers

```
Read /rules.md and _dev/ROADMAP.md first. This prompt is COMPLETE only when it is executed fully, every error is fixed at
once, _dev/check.sh prints COMPLETE after the last change, and it is deployed. If even one is missing, start your reply with
"INCOMPLETE — <what is missing>" and keep working. New rule = new test. No client data anywhere in the repository.

Phase C-6 (ROADMAP C4.3–5 + C5 rest + C6):
1. FS from Accounts into the FS task; AOC-4 / MGT-7 figures vs FS; PF / ESI / PT challans vs salary ledgers; 2B result
   linked to the 3B entry.
2. Workload / calendar per person, reminders; client paper requests with WhatsApp text, tracked till received.
```

## C-7 — billing

```
Read /rules.md and _dev/ROADMAP.md first. This prompt is COMPLETE only when it is executed fully, every error is fixed at
once, _dev/check.sh prints COMPLETE after the last change, and it is deployed. If even one is missing, start your reply with
"INCOMPLETE — <what is missing>" and keep working. New rule = new test. No client data anywhere in the repository.

Phase C-7 (ROADMAP C8): fee per client and service -> invoice -> dues list, with tests.
```
