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
| O0–O7 | Orders, purchase, MRN, costing | see **Part C** at the end (planned, added 23 Dec 2026) |

### ★ Already built — do not rebuild (check before starting any item)
GSTR-2B reconciliation (`bkG2bParse`, `bkG2bRecon`), bank reconciliation (`bkBrsHtml`), fixed-asset register (`bkFa*`),
TDS pages and 26Q data (`bkTdsPage`, `bkTdsData`), 16(4) / Rule 37 checks, filed GSTR-1 reconciliation (`bkR1f*`),
cost-centre report, month-wise columns, consolidation of states, Tally push of app entries (`tlPush`).
Compliance side (Nov 2026): **GST check** on GSTR-1 / 3B entries (`openGr`, `grChecks`, `grR86`: working ↔ GSTR-1 ↔ 3B ↔ 2B
totals; Rules 86B (1% cash, per-client exception `gst86b`, cumulative-FY test), 88C, 88D, 37A, 42/43, 37, 16(4), 17(5); RCM ITC
and RCM in cash; unclaimed 2B ITC; late filing with late-fee / interest estimate; optional payment register `grParsePay`,
purchase register `grParsePR`, e-invoice list `grParseEI` + per-client e-invoice flag `einv`; per-firm working names in ⚙
`settings/gst_work`, `grCfg`); **FS parts** (`fp*`); **law-update learn-and-ask box** (`lq*`); **Tax Year** label (`yrTag`);
**what's-new card** (`WHATS_NEW`).
Phase 0 produces the full list (`_dev/FEATURES.md`).

---

## Law compliance (added 14 Dec 2026)
Source of each item: law feed (`law_updates.json`), Companies (Accounts) Rules, Income-tax Rules 2026, DPDP Act / Rules 2025.
Items marked **Phase 1** go before any new feature. Each law item needs its own test (rules.md 1.4).

### L1 Phase 1 — already in force
1. Audit trail that cannot be switched off: every add, edit and delete logged with user, time, before / after value
   (Companies (Accounts) Rules, rule 3(1) proviso — in force from 1 Apr 2023). Moves M9.2 here. Test: a delete or edit
   with the log off is refused.
2. Edit log kept at least 8 years (ref: section 128 Companies Act; CA to confirm). Test: retention setting = 8 years.
3. Books accessible in India and daily backup on servers in India (Income-tax Rules 2026, rule 46(8), from 1 Apr 2026;
   reference only — CA to confirm). Check the hosting region of the database and backup location. Test: backup location = India.
4. Annual intimation of cloud / service provider and the person in control in India (Companies (Accounts) Rules, rule 3(6)).
   Owner task with a checklist. Done when: intimation filed with the company's annual return.
5. Repository private now (moves M8.1 here). Client data must not sit in a public repository (SPDI Rules 2011 still apply until May 2027).
   Done when: repo private and the leak guard over full history = 0.

### L2 Phase 2 — before the 1 Jan 2027 deadlines
1. E-way bill number: 14 digits from 1 Jan 2027 (GSTN advisory 687). Validation in M1 and M4 accepts 12 and 14 digits
   during transition, flags any other length. Test: 12-digit and 14-digit fixtures pass; 13-digit fails.
2. E-invoice for RCM self-invoices and import of services from 1 Jan 2027 (GSTN advisory 688). Add to the e-invoice list (M4.1)
   and to the GST check. Test: an RCM self-invoice without IRN is flagged.
3. Scrap purchases: RCM, 2% TDS and registration (CBIC Notif. 04, 06, 07/2026). Add the rule to the GST check (M4.5).
   Test: scrap purchase from an unregistered supplier flagged.
4. Income-tax Act 2025 mapping (M5.1) and DTAA residence form 41 rule (CBDT Notif. 161/2026, 162/2026) for non-resident
   payments. Test: section table old ↔ new matches the Act.
5. Chemical trading alert: 47 chemicals need CAS and IUPAC names before 10 Jan 2027 (CBIC Circular 56/2026-Customs).
   Law-feed item tagged for chemical-trading clients. Done when the alert shows for a matching item.

### L3 Phase 3 — DPDP Act, before 13 May 2027
1. Privacy notice in the app and on the website (DPDP Act, notice duty).
2. Consent record for each personal-data item, and a way to withdraw consent.
3. Data retention and delete-on-request, per firm (merges with M8.3).
4. Breach process: detect, record, report to the Data Protection Board and affected persons.
5. Grievance contact and a named person for complaints.
6. Vendor / processor contracts updated (hosting, backup, SMS / e-mail providers).
Done when: each item has a checklist sign-off by the owner and a CA / lawyer review note.

### L4 Feed and process
1. Daily law-feed check (C2.4). Every entry has a date, a source link and an impact level.
2. Due-date table (C2.1) cites the notification number for every code.
3. Anything that changes a due date waits for the owner's confirmation (C2.2).


### L5 Case-law search (added 14 Dec 2026)
1. Search court and tribunal orders online: GSTAT, High Courts, Supreme Court, ITAT, Maharashtra MSTT and PT orders.
   Scope to start: GST Section 73 / 74 demands and appeals, Income-tax notices and appeals, MH Profession Tax appeals.
2. Each saved case stores only: court or tribunal, date, case number, act and section, issue in one line, outcome,
   link to the official or trusted source. No client name, GSTIN or PAN is stored.
3. Sources used: court or tribunal website first; news and summary sites only as a pointer, with the official text checked.
4. Case list is searchable inside the app by Act, section, court and outcome; linked to a notice case only by the owner's click.
5. Test: a saved case with a missing source link is refused; a search by section returns only matching cases.
   Done when (★): 20 real cases saved with source links, each checked against the official text, and the search returns them by section.

## M0 Engineering base
Gaps
1. One gate: `_dev/check.sh` — syntax, build, full test suite, leak guard over files **and git history**, no attribution lines.
   (Added in v2; it needs the private data files and the private leak-pattern file through env variables.)
2. ★ The suite that actually runs must be the repo copy (`_dev/tests_rules.js`); without data files `check.sh` stops with
   "INCOMPLETE: data file not set" instead of crashing.
3. Python tests in `_dev/tests/`: fix or delete each (no silent stale tests).
4. `_dev/modules/*.js` copies are stale: regenerate from markers or remove.
5a. Each owner-visible change adds one line at the top of `WHATS_NEW` (shown once per person); tests hide `#wnCard`.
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

7. 22 Dec (HANDOVER 97): 563 vouchers of one state sit in the other state's book (FY 2021-22 to 2025-26). Owner removes 107 with the app's button after a backup;
   to build after his OK: the same "view / remove" list also for years before the linked Tally company starts (456 vouchers). Test: afterwards no Tally GUID is in both books.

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
4. 22 Dec: books that cannot be read now say why, and are fetched directly when the live connection hangs (HANDOVER 95, 96). Open: owner to confirm on his PC; saving still needs the live connection.
Done when (★): for each state and all states, every TB ledger and every P&L / BS total, Apr–Nov, within ₹1 of the private
Tally export; unexplained differences = 0.

## M4 GST
Gaps
1. E-invoice list and e-way list vs books (missing / cancelled IRN) — after M1. (Upload-based IRN check exists in the GST check.)
2. Place-of-supply guessed from narration shown as a "please confirm" list, not silent.
3. 2B: use the existing reconciliation; add month-by-month follow-up of mismatches.
4. Annual return (GSTR-9 / 9C) figures from books.
5. GST check (`gr`) gaps:
   a. Cash paid in 3B table 6.1 vs the working's "cash required" (today only 86B uses 6.1).
   b. Rule 88A — order of ITC use (IGST credit first) from 3B table 6.1.
   c. Table 3.2 — inter-state supplies to unregistered / composition / UIN vs GSTR-1 (needs POS-wise data).
   d. Late fee with the real turnover-based caps (22 Dec: dashboard estimate now stops at ₹10,000 a return; ₹2,000 / ₹5,000 slabs by turnover still to do).
   e. Rule 86B: keep the exception proof (file) on the client; the cumulative-FY test counts only uploaded months — show
      which months are missing.
   f. Sec 17(5) by supplier name is a guess — prefer purchase-register ledger / HSN; tune keywords on real data.
   g. Test the optional registers (payment, purchase, e-invoice) on the owner's real files (privately); today synthetic only.
   h. When books are synced (M1), fill the GST check from books automatically instead of an uploaded working.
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
4. ★ Import past cases (added 14 Dec 2026): every case handled in the past (notices, appeals, hearings, payments) is loaded into the
   app, so the case file, timeline and reminders show the full history.
   a. Owner lists where past cases are kept today (Excel, paper, mail, Tally, other) — one source at a time.
   b. One import template (CSV / XLSX): firm, notice no., Act, section, form, tax year, received date, stage, every step taken
      (date, type, reference, amount, note), next date and what it is for.
   c. Import screen: preview of every row, errors listed, duplicate check by notice number, nothing saved until the owner clicks Save.
   d. Real client files are uploaded only inside the app (never committed). Tests use made-up rows.
   Done when (★): rows in the source file = cases in the app; each imported case opens with its timeline and reminders; a re-import
   adds no duplicates; a test covers a row with a missing field and it is reported, not silently dropped.
Done when (★): synthetic notices (one per rule, both Acts) give Act, section, form, tax year and deadline exactly.

## M8 Platform & security  (★ the private-repo step moves to Phase 0)
Gaps
1. ★ (moved to L1.5) Repository private (owner checks his GitHub plan) or hosting moved; history already scrubbed — re-check with the gate.
2. ★ Firestore rules tested with the emulator in the gate.
3. Backups and restore of one firm; deleting a firm's data; privacy policy before DPDP duties start; bulk client import;
   DSC register; alert for new requests (HANDOVER §7).
3a. One Firestore rules batch (owner pastes the whole text once — he dislikes repeated pastes): services gating in rules,
    audit log (C5.1), firm deletion, client upload link (C6.3).
4. Split of the 2 MB file into modules — ★ only after M0 baseline and M3 comparison exist, so behaviour is provably unchanged.
5. DONE 22 Dec 2026 — closed tab asks for the password again; idle log-out after sleep; log out in one tab = all tabs
   (HANDOVER 91, `_dev/tests/session_test.py`).
6. LATER (owner, 22 Dec 2026: "will do later") — clear the browser's saved copy of the data at log-out (safer on a shared computer; each login then loads everything
   again — slower and uses more of the free daily reads; unsent offline entries must be sent first).
7. LATER (owner, 22 Dec 2026) — make the planning and source private (how, for L1.5 / item 1). Today anyone can open `_dev/…` on the site.
   Do NOT just switch this repository to private: on GitHub Free that takes the website down.
   a. New private repository (free) gets everything: `_dev`, rules, roadmap, tests, full history (= the backup).
   b. This public repository keeps only what the browser needs: `index.html`, `404.html`, `manifest.json`, `icon.svg`, `.nojekyll`,
      `law_updates.json`, `kb_extra.json`, `tally-bridge*`, `bill2tally/`. Address, logins and data stay the same.
   c. Old history and branches of the public repository are cleared only after (a) is checked and the owner says yes.
   d. `check.sh`, `CLAUDE.md` and the build are changed to build in the private repository and copy the result here; the daily
      law-update task is pointed to the right place.
   Done when: the site opens and signs in as before; `/_dev/ROADMAP.md` gives "not found"; the private copy has the full history.
   Stays visible in any case: the code of `index.html` itself (every browser downloads it). Client data is guarded by login + Firestore rules.
8. DONE 22 Dec 2026 — new professional look, on for everyone after the owner's OK (HANDOVER 98); old look = `?look=old`, new = `?look=new`
   or 👤 menu → "🎨 नया रूप देखें / Try the new look" (back with "Old look"), remembered per browser. Default set by `LOOK` in
   `_dev/site/build.py`, build, push (the old look stays available in the 👤 menu). Files: `_dev/look/`.
   Added 22 Dec (owner's screenshot): dashboard "Most important" (at most 5 lines) + department tabs with counts, one line per return, each
   month a button with its state; old late list folded. Live for everyone.
Done when (★): repo private; leak guard over full history = 0; rules tests pass; restore of one firm gives the same TB.

## M9 Books integrity ★
Gaps
1. Tally-linked books are pull-only by default; `tlPush` only on an explicit owner action; test that nothing is pushed by accident.
2. (moved to L1.1) Audit trail of every edit / delete made in the app (who, when, before / after) — Companies (Accounts) Rules, rule 3(1).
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
`FORM_PAT` knows only GST forms today), GSTR-1 / 3B figure reading (`grParse1`, `grParse3B`), GST check (`gr`, see Part A built list; `grParsePay` reads a payment register for Rule 37),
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
3. Daily law updates reach the site too — owner decided (16 Nov): updates come only from the daily Claude task (no GitHub /
   Gemini / news search); make that task also write `law_updates.json` or a provider-approved list. `lq` works on whatever arrives.
4. ★ Law-update check, every day (added 14 Dec 2026): each new central notification, circular, GSTN advisory and DGFT notice is
   checked against its official source and added to `law_updates.json` with date, number, source link, impact and Hindi text.
   Gaps: the 4 old undated entries now have dates (14 Dec); the test has no known-undated list any more;
   the feed had nothing for 13–14 Dec, and the 9 Dec CBDT corrigendum (166/2026) was added on 14 Dec.
5. ★ OPEN (23 Dec 2026) — the weekly Claude task (Monday 7:43 IST) must put its updates on this site by itself.
   Done 23 Dec: the owner turned the task back on; its instructions now say: add to `law_updates.json`, run the two checks, push to main, then
   copy to the Claude app's list; look back from 7 days before the newest `date`, so a missed week is caught up.
   NOT working yet: test runs of 23 Dec 7:43 and 9:09 both ended normally, the second found 10 new changes and wrote them to the Claude app's list, but
   nothing reached GitHub. Cause not known; the run's own last message has to be read (owner opens it from the task's page). Then fix, run once more.
   Left for that next test: 40/2026-Customs (ADD), HFC R-125 from China, 22 Dec (no source found by hand on 23 Dec; check before adding).
   Till then: updates are added by hand in a chat (last done 23 Dec, covering up to 21 Dec).
6. ★ DONE 23 Dec 2026 (owner: "send everything; the system must decide what is of use to whom — Claude's job is only the search"). The search leaves nothing
   out as "not relevant"; the app decides per client (`lawFit` in `_dev/index.html`): words of the update against the client's type, GSTIN, states, staff,
   activities, turnover, registrations, and the goods in the books (HSN, names; or the new HSN line in the business profile). Answer = applies / asks once /
   not concerned, always with the reason; answers are kept on the client (`lawAns`) and decide later updates of the same kind. Badge counts only relevant ones.
   Next, when he asks: per-client list of law changes; country of import read from the purchase books instead of asking.
Done when (★): every code has a dated source row; an extension test moves exactly the matching unfiled entries.

## C3 Proofs for every return
1. ★ Extend `FORM_PAT` and `pdfFacts` (not new readers) to: TDS return (FVU / 27A / TRACES status), ITR-V / ITR ack,
   tax-audit ack, AOC-4 / MGT-7 / DIR-3 / DPT-3 / MSME-1 SRNs, PF ECR / challan, ESI challan, PT / LWF receipts,
   CMP-08, GSTR-9 / 9C — at least 15 forms.
2. Bulk upload of old proofs with auto-matching.
3. ★ Scanned proofs: on-device OCR only (no paid Claude key on the site).
4. FS parts (`fp`): test heading detection on the owner's real statements (privately) and widen the heading list.
Done when (★): each form passes on a synthetic sample in tests **and** on one real sample checked by the owner (never committed).

## C4 Return checks — TDS then ITR first ★ (as agreed on 17 Nov; belated / revised ITR deadlines are near)
1. TDS: working ↔ return ↔ challans ↔ books TDS ledgers; 201(1A), 234E, 206AA / 206AB, short rate, TRACES defaults.
   Files to ask the owner for (one client, one quarter, read privately): TDS working Excel, filed 26Q / 24Q (FVU .txt /
   Form 27A / TRACES statement status), TRACES justification report / default summary, challan 281 PDFs. Keep the firm's
   working format configurable (⚙ names, like the GST check). Also 271H; due dates 7th (March 30 Apr), returns
   31 Jul / 31 Oct / 31 Jan / 31 May.
2. ITR: ITR vs 26AS / AIS / TIS vs books; 234A / B / C, 234F, 44AB, loss carry-forward, 43B(h), 40(a)(ia).
   Files: ITR JSON / PDF + computation, 26AS, AIS / TIS (PDF / JSON), Form 16 / 16A, advance-tax / self-assessment challans;
   tax year vs AY (Act 2025 from FY 2026-27); reuse `at`.
3. ROC: FS from Accounts (Schedule III), AOC-4 / MGT-7 figures vs FS. 4. PF / ESI / PT challans vs salary ledgers.
5. ★ GSTR-2B result (`bkG2bRecon`) linked to the GSTR-3B entry.
Done when (★): TDS — 6 seeded errors (late deposit, short rate, 206AB, 234E, missing challan, section mismatch) all caught,
0 false flags on a clean file; ITR — the same with its own seeded errors.

## C5 Team & workload
1. ★ App-wide audit log built on `log` / `vLogAct`; a junior cannot edit or delete a log row.
2. Workload / calendar per person; overdue per person. 3. Reminders (in app; email / WhatsApp later). 4. Timesheets (later).
5. Team invite: the app sends no invite e-mail — after inviting, show a ready WhatsApp message with the sign-up steps
   (open site → Sign up with the invited e-mail → verify link → Sign in).
6. E-mail reminders: free scheduled sender (e.g. Google Apps Script from the firm's own Gmail, ~100 mails / day). Team first.
Done when: every create / edit / delete / file / approve writes a log row (tests); demo self-check stays 47 ok · 1 to check · 0 problems.

## C6 End-client side ★
1. "Waiting for client papers" → a request with the list of papers, sent as WhatsApp text, tracked till received.
2. End-client portal (the practice's clients log in) — later; different from the firm-branded login pages built on 23 Nov.
3. Client upload link with each reminder: no login, one compliance + one period only, closes itself after 15 days or when the
   task is done; uploads land in a "to check" list; auto-accept only when GSTIN / PAN, tax period (not upload date — October
   GSTR-1 data sent in November = October) and no duplicate all match; scans and mismatches go to the team. Needs the rules
   batch (M8.3a).
4. Client e-mail reminders in the CA firm's own name, with the client's e-mail and a "send reminders" tick on the client.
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

---

# Part C — Orders, purchase, goods receipt (MRN) and stock costing  (added 23 Dec 2026, from the owner's discussion)

**Status 23 Dec 2026: first version built on branch `orders-part-c`, NOT live** (code block ORD-PARTC in `_dev/index.html`, test `_dev/tests/orders_test.py`, `orders_site_test.py`).
It goes to the live site only after `check.sh` says COMPLETE with the owner's two Data files, and his own look at it.
- Built: O0.1–5 · O1 all · O2.1–7 · O3 all · O4.1–9, 11, 12 (as a separate report; balance sheet and P&L are not touched) · O5.1, O5.2 list, O5.3 · O6.1, O6.4 (credit note).
- Owner's points of 23 Dec (built): PO only from a requisition (setting), requisition may hold other items such as pens (not stock), requested / ordered / balance per line, supplier list limited to those who quoted or supplied the item with their rate;
  MRN and delivery note open as a full form (supplier → his pending orders); excess receipt allowance % (default 0, the rest is marked for return); purchase / sales voucher has "Against MRN / delivery note"; provisional and final MRN each wait
  for sending to the supplier (setting); invoice-like print of every document, print from the list; no window opens by itself after a save. Later, if wanted: real sending through the owner's Microsoft 365 (needs his IT admin's approval).
- Ready text only: O2.8, O3.8 (opens the user's own mail / WhatsApp; rates are typed in by hand).
- Still to build: O0.6 rights in the Firestore rules (today limits hold on the screen only) · O4 value into the balance sheet / P&L (needs baseline, phases 1, 3, 4) · O4.4 tax / duty adjustments of s. 277 ·
  O4.10 (the rate is the one typed in the PO; exchange difference by normal voucher) · O5.2 month-end provision · O6.2 e-way / e-invoice file · O6.3 separate ship-to GSTIN field · O6.5 godown transfer · O7 Tally link for orders ·
  reminder of the check days outside the app · batch-wise free stock · automatic mail (owner's decision on a mail service).

**Owner's decisions**
1. The software stands on its own: every step works without Tally. Tally is a link, not a need.
2. The system gives options; each client sets his own (method, batches, limits, days). No fixed names, amounts or levels.
3. An old version is kept before every change; records already made are never altered by a new setting.

**Whole flow**
Buying: requisition → technical sheet → rate request → comparison → PO + approval → provisional MRN → quality check → final MRN → bill matched with PO and MRN → payment.
Selling: quotation → sales order → credit check → delivery note → invoice → return MRN → credit note.

| # | Module | Covers |
|---|--------|--------|
| O0 | Settings, rights, approvals | options per client, who may do what, limits by amount |
| O1 | Sales orders | order, delivery note, invoice from order, pending orders, closing, free stock, credit limit |
| O2 | Purchase | requisition, technical sheet, rate requests, approved vendors, PO |
| O3 | MRN | provisional and final receipt, quality check, rejection, vendor message |
| O4 | Stock costing | FIFO / average / LIFO, batches, landed cost, NRV, expiry |
| O5 | Bill matching & vendor rating | PO ↔ MRN ↔ bill, goods received without bill |
| O6 | Dispatch, returns, transfers | transporter details, e-way / e-invoice, sales return, godown transfer |
| O7 | Tally link for orders | orders and notes both ways, no double entry |

## O0 Settings, rights and approvals
1. Settings per client: costing method and start date, batches yes / no, mfg and expiry dates yes / no, accounting framework, negative stock (stop or warn), MRN check days.
2. Rights per user: technical person edits only the technical sheet, purchase only PO, checker only the quality check, and so on.
3. Approval limits: the client sets each user's limit and who comes above him; as many levels as he wants.
4. Stand-in approver while the approver is on leave (from – to dates).
5. Every approval, refusal and change is kept: who, when, before / after (uses the audit log, C5.1).
6. ★ Rights and limits must also be enforced in the Firestore rules: today any member who can write can write everything. Goes into the one rules batch (M8.3a).
Done when: a user above his limit cannot approve, on the screen and by a direct write to the database; the stand-in works only between his dates.

## O1 Sales orders
1. Sales order: customer, item, qty, rate, delivery date, customer's PO no.; changed orders keep the earlier version.
2. Delivery note against an order, in parts; the balance qty is worked out by itself.
3. Invoice from the order or delivery note in one click, nothing typed again.
4. Pending orders: by customer, by item, late ones first.
5. Close an order or its balance qty with a reason.
6. Free stock = stock − held for check (O3) − kept for other orders.
7. Credit limit and overdue check: the order stops and goes for approval (O0.3).
8. Quotation / proforma that turns into an order.
Done when: ordered = delivered + pending + closed on every order line, tested with part delivery, return and closing.

## O2 Purchase
1. Requisition: item, qty, needed by, asked by.
2. Technical sheet per item (grade, purity, packing, COA needed or not): only the technical person can write it; every version kept.
3. The PO and rate request carry the sheet's current version by themselves; purchase cannot change it. The PO always shows the version it was sent with.
4. Rate request to **all** vendors of the item, approved or not, with qty, date and technical sheet.
5. Comparison side by side: rate, delivery time, payment terms, landed cost; non-approved vendors are marked.
6. Good rate from a non-approved vendor → button to the technical team; their answer (can be fixed / cannot, reason) is kept; if fixed, the vendor becomes approved for that item.
7. PO: approval by amount (O0.3), pending PO by vendor / item, closing the balance; foreign currency POs.
8. ★ The site has no server, so it cannot send mail with attachments by itself. First version: ready-made mail / WhatsApp text the user sends.
   Automatic sending and rates filling themselves in (a link where the vendor types his rate) need a mail service / server: owner to decide, may cost money.
Done when: one item goes requisition → PO with the right sheet version; a PO above the limit cannot be sent without approval.

## O3 MRN (goods receipt)
1. **Provisional MRN** when the vehicle arrives: PO, vendor, LR no., vehicle, bill of entry (import), qty as received. Printed on it: "Subject to quality and quantity check". Copy for the transporter.
2. Goods lie in "check pending": visible, but cannot be sold, used or promised to an order.
3. **Quality check** by a user with that right, against the technical sheet version of the PO: passed / rejected / short / excess, with reason.
4. **Final MRN** after the check: batch, mfg / expiry date, godown; only passed goods become free stock.
5. Client settings: days allowed for the check, reminder after that, and what happens then — default: goods stay held (never passed by themselves unless the client chooses it).
6. Rejected goods: return to the vendor (debit note from here) or keep at a lower rate.
7. Payment to the vendor is held till the check is done.
   ★ For micro / small vendors show the MSMED Act due date beside the hold: an objection must be sent in writing within 15 days of delivery, otherwise the goods count as accepted and the payment period runs. An open check does not stop it.
8. Vendor message (received, short / excess, rejected with reason, debit note): sent by itself or after the user looks at it (same limit as O2.8).
Done when: qty received = passed + rejected + still in check; held goods appear in no order, invoice or free stock.

## O4 Stock costing  (extends M2 — same engine, not a second one)
1. Method chosen by the user: FIFO (default), weighted average, LIFO; with a start date (e.g. 1 April, 1 May). Figures before that date do not move.
2. A change of method asks for the reason, is recorded, and shows its effect on stock and profit (accounting policy change).
3. Framework setting: AS 2, Ind AS 2, IFRS (IAS 2), US GAAP. LIFO: allowed under US GAAP; under the others the app warns, and FIFO or average value is always shown beside it.
4. India tax: value under ICDS II shown separately — Income-tax Act 2025 s. 276 / 277 (was 145 / 145A), lower of cost and NRV, taxes and duties as s. 277 says.
5. Batches: chosen batch → that batch's cost. Not chosen → FIFO takes the oldest, LIFO the newest, or expiry-first if switched on. Different rates inside one batch → average within it.
6. Goods that are not interchangeable (special order) → their own actual cost.
7. Returns go back into the layer / batch they came from.
8. Year end: lower of cost and NRV, item by item; the user enters or confirms the NRV; no set-off between items.
9. Landed cost: customs duty, freight, clearing bills — also when they come later — spread over the purchase batch by qty or value. ★ GST that is taken as ITC (IGST on import too) is not part of book cost. If part of the batch is already sold, that share goes to cost of sales.
10. Import: cost at the exchange rate of the receipt date; the difference on payment goes to exchange gain / loss.
    ★ To settle with the owner's auditor: advance payments, and which date counts (risk passed / bill of entry / receipt).
11. Negative stock: stop or warn, client's choice. Stock ageing and expiry alert (30 / 60 days).
12. ★ Tally-linked books: the item's method in Tally stays the default (M2.1, rule 2 "behave like Tally"). If the user picks another method here, both values are shown with the difference.
Done when: M2's test passes, plus made-up cases for each method, change of method mid-year, batch chosen / not chosen, return, late freight bill and NRV below cost.

## O5 Bill matching and vendor rating
1. Three-way match: vendor bill ↔ PO (rate) ↔ final MRN (passed qty). Difference beyond the client's allowance → bill held for approval.
2. Goods received, bill not received: list; month-end provision proposed, reversed when the bill comes.
3. Vendor rating: on time, rejection %, rate against others; shown in the comparison (O2.5).
Done when: a bill with a wrong rate or more qty than passed cannot go to payment without approval; provision and reversal balance to zero.

## O6 Dispatch, returns, transfers
1. Delivery note carries transporter, vehicle and LR no.
2. ★ E-way bill can be made on a delivery challan; an **e-invoice (IRN) is made only on the tax invoice**, credit or debit note, never on a delivery note. First version: JSON file for the portal; direct API needs a server / GSP.
3. Ship-to GSTIN field from the start. The rule making it compulsory is on hold (GSTN advisory of 29 July 2026) — check again before building.
4. Sales return: return MRN → quality check → credit note; good stock back to its batch, bad stock kept apart.
5. Godown transfer with batch, same cost out and in.
   ★ Between two GSTINs of the same company (two states) it is a taxable supply: tax invoice + e-way bill (and e-invoice where it applies), not a plain transfer (with M2.6).
Done when: a transfer changes no total stock value; a two-state transfer appears in both states' GST.

## O7 Tally link for orders
1. Setting per client: where orders are made — here or in Tally. Made in one place, it reaches the other.
2. Sync of sales / purchase orders, delivery and receipt notes (not read today); matched by Tally GUID so nothing is entered twice.
3. Sending to Tally only on the user's own click (M9.1).
Done when: an order made on either side is there exactly once on both; tested on a test company first.

## Phases of Part C (one at a time)

| Phase | Work | Needs first |
|-------|------|-------------|
| O-1 | O0 settings, rights, approvals | Phase 0; one rules paste by the owner |
| O-2 | O1.1–5 sales order → delivery note → invoice, pending orders | O-1 |
| O-3 | O2.1–3, 7 requisition, technical sheet, PO + O3 MRN with quality check | O-1 |
| O-4 | O4 stock costing | Phases 1, 3, 4 (Tally sync, comparison, one cost) |
| O-5 | O1.6–8 free stock, credit limit, quotation + O2.4–6 rate requests and comparison | O-2, O-3, correct stock qty |
| O-6 | O5 bill matching, provision, vendor rating | O-3, O-4 |
| O-7 | O6 dispatch, returns, transfers | O-2, O-4 |
| O-8 | O7 Tally link for orders | Phase 1, O-2, O-3 |

**Owner still to decide:** (1) mail service for automatic mails (O2.8); (2) start Part C now, or finish Phase 0 and Phase 1 first (recommended: Phase 0 first, because the gate protects everything after it).
