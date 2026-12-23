# Compliance Record app — handover for a new chat

Written 16 Nov 2026 at the end of a very long build chat. Read this fully before changing anything.
Everything needed to continue is in this repository under `_dev/`.

## 1. Who the user is and how to work with them

- Mukesh — runs a CA / compliance practice in India. Timezone Asia/Kolkata. Uses a phone and an HP laptop (Windows, Chrome).
- Writes Hinglish / Hindi, sometimes English, often by voice (expect transcription slips).
- **Reply in simple Hindi (Devanagari). Short, result first, mobile-friendly.** No jargon; say "साइट", "नियम", "बटन".
- When he must do something in Firebase / GitHub / the site: give **numbered steps with the exact on-screen button names**. He sends photos of his screen when stuck.
- Rule from day one: small tasks first, keep every existing feature.
- He is not technical. Do not ask him to edit code. If Firebase rules must change, give the **whole rules text** to paste (Ctrl+A, paste, Publish) — never "find these two lines".
- **Batch Firebase-rules changes.** He has pasted rules three times already and was annoyed. Collect rule changes and give them once.
- Be honest about what was and was not tested. Rules cannot be tested here (see §8).
- His email is private: never put it in public files or send it to outside services. Since 23 Nov 2026 the rules no longer contain his email (config/app create is closed because the record exists).
- Never ask for passwords, OTPs, API keys in chat.
- He worries about usage/credits: avoid unnecessary web searches and long replies.

## 2. The two deployments

| | Claude app (artifact) | Website |
|---|---|---|
| URL | https://claude.ai/artifact/1k5Tiz3oej2z2NkQZE5QDf | https://mukeshcompliances.github.io |
| Slug / repo | artifact slug `0603bb2c-8e71-4946-80e2-1209c72545ca` (last version `1794795514-d257`) | repo `MukeshCompliances/mukeshcompliances.github.io`, branch `main`, GitHub Pages |
| Data | artifact db (collections at top level) | Firebase project id `mukeshcompliances`, Firestore default DB, Spark (free) plan |
| Login | Claude account | Firebase Auth: Email/Password + Google |
| Claude features | yes (`sample` capability) | **no** (no API key; `sample` is null) |
| Use | testing + Claude-powered features | real daily work, multi-firm product |

**Agreed workflow:** every app change goes to the Claude artifact first, he tests, and only after his OK it is pushed to the website. Exception: things that exist only on the site (login, firms, provider panel) go straight to the site after local tests.

The artifact's declared capabilities: `{assets:{}, db:{rules:[{path:"",read:"view",write:"interact"}]}, downloads:{}, user:{scopes:["profile"]}, sample:{images:true}}`. Publish with `publish_files` (needs `base_version` from `get_artifact`).

There is one scheduled task: "कानून के नए बदलाव – रोज़ की खोज", daily 07:43 IST, writes law updates into the **artifact's** `law_updates` collection only (not the site).

## 3. Repository layout

```
/                      the live site (GitHub Pages serves this)
  index.html           BUILT file = app + site layer. Never edit by hand.
  kb_extra.json        extra question-bank answers the site loads at start ([] now)
  law_updates.json     law updates the site imports into each firm ([] now)
  manifest.json, icon.svg, .nojekyll
/_dev/
  HANDOVER.md          this file
  index.html           APP SOURCE (single self-contained file, ~850 KB). Edit this.
  modules/*.js         reference copies of each module as last spliced into index.html
  site/shim.html       the site layer (Firebase login, firms, provider panel, idle log-out)
  site/build.py        builds ../index.html + shim + firebase_config.json -> site/out/
  site/firebase_config.json   public web config of the Firebase project
  site/firestore.rules        rules to publish (no email inside since 23 Nov 2026)
  tests/*.py           Playwright tests; tests/site/fakefb.js = in-memory fake of Firebase
  tests/samples/       synthetic sample files made for tests (no real client data)
```

**Deploy the site:** `cd _dev/site && python3 build.py` → copy `out/index.html` to the repo root → commit → push.
Commit messages end with the attribution lines the session provides.

**How modules are added:** each feature is a block of JS appended inside `_dev/index.html` just before the line
`paintStatic();render();init();` + `</script>`. Later modules wrap earlier functions (`const _old=fn; fn=function(){ _old(); … }`). The `modules/*.js` copies are for reading; the source of truth is `index.html`. When changing a module, edit the copy and re-splice it (replace from its `/* ===== xx:` marker to the next marker), or edit `index.html` directly and keep the copy in sync.

**Tests** were written for paths like `/home/claude/compliance-app/index.html` and `/home/claude/tests/...`; adjust paths when running elsewhere. They need Playwright (Python), and `pdfjs-dist@3.11.174` + `xlsx@0.18.5` from npm for tests that read PDFs/Excel (the app loads these from cdnjs; tests route cdnjs to local copies). Key ones:
- `demo_test.py` — in-app self-check; expect "47 ठीक · 1 देखें · 0 दिक्कत" outside Claude.
- `kb_test.py` (39/39), `tr_test.py`, `at_test.py`, `fr_test.py`.
- `site2_test.py` — the whole site layer on the fake Firebase (firms, migration, request/approve, paid period, services, updates, idle log-out, sign-up screens). Takes ~100 s.
- Four notice tests (`att`, `case`, `c2`, `cr`) and the older sample PDFs are **not** in the repo because they contain real client references; rebuild them with synthetic samples if needed. Tests that read other PDFs (`ins`, `nt`, `period`, `fs`, `pc`…) need samples that are also not included.
- `mn_test.py` has a stale step (a sheet stays open and blocks a nav click) — pre-existing, not a regression.

## 4. What the app does (all in `_dev/index.html`)

Tabs: dashboard, list, clients, vault, documents, 📮 notices, 🛡 insurance, 📰 law updates, 📘 learn, 👥 team. Languages: Hindi, English, Chinese (`bt(hi,en)` helper; Chinese via `zhT`, Claude-translated and cached in `i18n_zh`).

Modules in creation order (marker name → what it is):
- core: clients (`parties`), compliances (`items`), generation `generate(p,startM,to)` by entity/GST/TDS/etc., proofs upload with period matching (`periodFacts`, `compareFacts`, AY = FY+1, payment challans matched by payment date), vault (master password never stored), roles.
- `lu` law updates · `biz` "which compliance applies and why" (state, activity, turnover, employees → PT/LWF/ITC-04/FSSAI/licences) · `mn` filing manuals + 🆘 error helper · `ins` insurance tracker · `nt` notice tracker · `demo` demo mode + self-check · `bk` backup/import + invites · `case`, `cs2`, `qa`, `fx`, `att`, `cr` notice case timeline, auto-detect step from paper, Q&A, one-tap actions, attachments, relation check · `zh_fix`, `zhdyn` Chinese · `tm` timing (late / due / period running / upcoming; future work hidden until its time; dashboard order "coming due first, then old late") · `fs` Balance Sheet & P&L entry + checker (tally, rounding vs actual figures, Schedule III basics, UDIN 60 days).
- `kb` **question bank** (answers without Claude): ~40 bilingual Q&As with sources, matcher that understands differently-worded questions (synonym map Hindi/Hinglish/English, fuzzy spelling, idf scoring, "did you mean", learns from picks in `kb_learn`), unanswered questions saved in `kb_asked` with a "copy all" button so he can paste them to Claude; extra answers come from `kb_extra.json` (site) / `kb_extra` collection.
- `tr` **TDS check**: working (Excel/CSV/PDF or manual) ↔ challans (PDF or manual) ↔ certificates; month and section differences, late-payment interest estimate, unread challans kept in yellow to complete, differences accepted with a reason, challans set aside with a reason. Collection `tds_recon`.
- `at` **Advance-tax check**: last year's computation (rate/regime, IT depreciation, add-backs) + this year's P&L (each head classified allowed / not allowed / check with reason and section) → total income → tax (FY 2026-27 rates; companies 25/22/30/15, firm 30, individual new/old slabs) → instalments 15/45/75/100% vs challans, interest estimate, Excel download. Collection `adv_tax`.
- `ft` **services per firm + updates** (site only; inert in the Claude app): catalog `FTG` (7 groups, every compliance code as `p_<code>`) + `FTM` (7 features `m_…`); `firm.features` map set by the provider; firm-side "seen" map in `settings/features`; newly allowed items show a "🆕 update" banner the firm admin turns on. UI-level gating only (not in rules).
- `fr` **Financial reports** per client: `p.fr = {mis,q,stock,prov,day}` → codes FR-MIS, FR-Q, FR-STK, FR-PROV in new category/group `fin` ("वित्तीय रिपोर्ट"); FS and UDIN-FS also group under `fin`.

Collections used by the app: compliances, clients, parties, members, vault (doc `meta`), vault_items, vault_log, settings (docs `email`, `access`, `features`), access_requests, law_updates, law_reads, manual_notes, error_cases, insurance, notices, app_feedback, i18n_zh, kb_asked, kb_learn, kb_extra, tds_recon, adv_tax, blobs (site only; files chunked in subcollection `p`).

## 5. The site layer (`_dev/site/shim.html`)

Injected right after `<body>`. Loads Firebase compat SDK 10.12.2, shows the login gate, and exposes `window.claude.use(name)` returning `db` (Firestore **scoped to the user's firm**), `user`, `assets` (files chunked into Firestore, max 10 MB), `downloads`. `sample` is absent.

**Multi-firm model**
- `config/app` `{owner: uid, support}` — the provider (super-admin). Only the email written in the rules can create it.
- `firms/{fid}` — fid = owner's uid (one firm per account). Fields: name, owner, ownerEmail, ownerName, phone, note, status, plan, trialEnds (ISO), trialEndsMs, pays[], features{}, stats{clients,users}, lastSeen.
- `firms/{fid}/members/{uid}` `{role,email,name}`, `firms/{fid}/invites/{email}`, `invidx/{email}` `{fid}` (lets an invited person find their firm), `users/{uid}` `{name,email,firm}`.
- All app data lives under `firms/{fid}/<collection>/…`. The provider is deliberately **not** allowed into firm data by the rules.
- Status: `pending` (request sent, app closed) → provider approves → `trial` with `trialEndsMs` (plan `demo` 30 days, or plan `paid` until a chosen date) or `active` (no end date); `stopped`, `rejected`. After the end date the firm is view-only (rules deny writes; shim reports role viewer).
- Provider panel ("🛠 फ़र्में", only for the super-admin): list of firms, pending requests on top with count on the button, approve demo / refuse, 💳 paid period (+1/3/6/12/24 months or a date, with a private payment note), ♾ forever, ⏸ stop, ✎ rename, 🧩 services (46 tick boxes, per group and per item), support contact.
- Login gate: tabs Sign in / Sign up (name, email, password, confirm), Forgot password screen, Google button, show-password eye. Email must be verified (token is refreshed after verification — this was a real bug, fixed). Session persistence = browser session; 20-minute idle auto log-out with a 1-minute warning; account menu (👤) with change password and log out.
- First owner login after the firms change copied old top-level data into `firms/<owner uid>` (copy only, nothing deleted).

**Verified on the real site by the user's screenshots:** request access → provider sees it → paid period saved; services button visible. Everything else on the site was tested only on the fake Firebase.

## 6. Current state on the real site (as of 16 Nov 2026)

- Rules published = `_dev/site/firestore.rules` (with his Gmail in place of the placeholder). Email/Password sign-in is enabled.
- His Gmail = super-admin and owner of firm no. 1 (default name "ABC"; he was told to rename it e.g. "Mukesh Compliances").
- He created a **separate ID for the client firm "ABC Industries Private Limited"** and gave it a paid period (it showed only 31 days, to 15 Dec 2026 — he may extend to a year). Its services were still "सभी" (never saved).
- The ABC data still has to be brought in: Claude app → 👥 टीम → 📦 backup download → on the site, logged in as the ABC ID → 👥 टीम → 📥 import. Not confirmed done.
- ABC's workers are in India; their managers are in China. Firebase/Google is blocked in China → decided: **managers use VPN** (no rebuild). Managers should sign up with email+password, not Google.

## 7. Pending work

His side: import ABC backup; rename own firm; fill support contact in the panel; save 🧩 services for each client firm; test from China over VPN; extend ABC's period if wanted; create vault master password; add juniors.

To build (agreed order, none started):
1. App-wide audit log ("who did what") — only the vault has a log now.
2. "Delete all data of a firm" + remove the old copy left in the provider's own firm/top level.
3. Tell the provider when a new request arrives (today it only shows when he opens the site).
4. Bulk add clients from Excel. 5. DSC register with expiry reminders. 6. Privacy policy + terms draft (DPDP: obligations bite 13 May 2027).
7. Later: billing, client portal, timesheets, calendar/workload view.
Older parked items: bulk upload of old proofs with auto-matching; daily law updates reaching the site (`law_updates.json`); OCR for scans on the site; notice-reply templates; "copy for Claude" button; email reminders; GST 2B reconciliation; remaining states' PT/LWF.

**Next rules batch (give all at once):** enforce `features` in rules (services are UI-only now); anything needed for audit log / firm deletion.

Claude features on the site need a paid Anthropic API key behind a small server (e.g. Cloudflare Worker). He chose not to do this now. Free alternatives were discussed (on-device OCR, templates, Chrome built-in AI, Cloudflare Workers AI); none built.

## 8. Limits to stay honest about

- The sandbox cannot open the live site or Firebase, and the Firestore emulator cannot be downloaded — **rules are never tested here**. Say so, and tell him exactly what to check on the real site.
- Services/feature gating and roles in the Claude artifact are app-level, not a hard wall.
- Scanned PDFs/photos cannot be read on the site (no Claude). Challan / Form 16A / Tally P&L / computation parsers were tested on synthetic samples only; real files may differ — ask him for a failing sample.
- The tax figures in the question bank and advance-tax module came from web searches in Nov 2026; several answers are marked "confirm with a senior" (no source). MAT/AMT, special capital-gain rates and marginal relief for surcharge are not computed.
- Drafts and answers must not invent figures or case law; mark `[TO CONFIRM]`.

## 9. Facts researched and built in (Nov 2026)

GSTR-1 11th, GSTR-3B 20th (QRMP 22/24), PMT-06 25th; GST late fee ₹[amt]/day (nil ₹[amt]) with caps ₹[amt]/2,000/5,000/10,000; GST interest 18%. TDS deposit 7th (March 30 Apr), returns 31 Jul/31 Oct/31 Jan/31 May; late deduction 1%/month, late deposit 1.5%/month, ₹[amt]/day fee. Belated ITR AY 2026-27 till 31 Dec 2026 (₹[amt] / ₹[amt]), revised till 31 Mar 2027 (fee after 31 Dec). CBDT Circular 07/2026: tax audit report 21 Oct 2026, audit ITR 21 Nov 2026. PF/ESI 15th; PF wage ceiling ₹[amt]from 17 Sep 2026. PT: MH 15, GJ 15, KA 20, WB 21, TS/AP/MP 10. LWF: MH 15 Jul/15 Jan, HR/PB monthly 15th, KA 15 Jan. GSTR-9 > ₹[amt], 9C > ₹[amt], e-invoice > ₹[amt]. AOC-4 30 days / MGT-7 60 days from AGM, ₹[amt]/day/form; one source says FY 2025-26 extended to 31 Dec 2026 / 31 Jan 2027 (unconfirmed). UDIN within 60 days. Advance tax 15 Jun 15%, 15 Sep 45%, 15 Dec 75%, 15 Mar 100%; no 234C interest if 12% / 36% paid in Q1 / Q2. FY 2026-27 slabs and company/firm rates unchanged by Budget 2026.


## Update 16 Nov 2026 (second chat)
- Site: Google Search Console verified (meta tag added in site/build.py) and imported into Bing Webmaster Tools.
- Tax Year (Income-tax Act 2025): proof check shows "Tax Year 2026-27 (= FY 2026-27)" for FY 2026-27 onwards, "AY … (= FY …)" before; label "Assessment year / Tax year". periodFacts already reads "Tax Year" as FY. Published to the Claude app (version 1794836188-9033); On the site too (pushed after his OK, 16 Nov).
- Invites work; the app sends no email. Person must Sign up on the site with the invited email. TODO: after inviting, show a ready WhatsApp message with sign-up steps.
- New ideas agreed (not started):
  - Email reminders via Google Apps Script (free, ~100 mails/day). Team first; clients later (send in the CA firm's name, client email + opt-in tick).
  - Client upload link with each reminder: no login, one compliance + one period only, auto-closes after 15 days or when done; uploads go to a "to check" list; auto-accept when Excel/text PDF matches GSTIN/PAN, period (tax period, not upload date: Oct GSTR-1 sent in Nov = Oct) and is not a duplicate; scans and mismatches go to team. Needs rules -> do with the audit-log rules batch.
  - Tally (Edit Log edition) two-way sync, in pieces, one per chat: 1 helper program on the user's PC checks Tally + open companies; 2 ledgers/parties in; 3 vouchers in; 4 invoice from site to Tally (shown first, added only after OK, never edits/deletes); 5 TDS/GST from entries. Per-user: helper on each user's PC, site user mapped to his Tally user name; queue if Tally closed. Test company first, backup before real company. Unverified how Tally records the user for imported vouchers — test first. User wants piece 3 (auto sync) but credits are limited.
- User has a weekly credit limit (44% used on Mon 16 Nov). One small task per chat.
- fp module (16 Nov; Claude app version 1794836931-835b, on the site too after his OK, 16 Nov): FS entry split into parts (bs, pl, notes, cf [company], ar [company/LLP/audit], dr [company], tar [audit]) stored in item.fp{k:{name,pages,text<=12k,file,at,by,scan?}}. "All in one PDF" splits pages by headings near the top of each page; scanned PDF -> manual tick + pages. Cross-check: same FY per part, same unit, P&L profit found in notes/BS reserves. All parts in -> status filed_proof (fpAuto), removing one reverts. List row shows 📑 n/N. FS added to NO_ARN. Test: tests/fp_test.py (synthetic PDFs in tests/samples/fp_*). Not tested on real statements.
- lq module (16 Nov, straight to site on his request): law update sheet gets 📘 plain summary, 6 quick questions, ask box (intent regex + sentence match + question bank); unanswered saved to kb_asked as "[title] question". Test tests/lq_test.py. Note: on the site law_updates.json is still [] — daily search writes only to the Claude app.
- What's new card (WHATS_NEW in fp module): shown once per person (localStorage). Add a new entry at the top for each user-visible change. It covers bottom buttons until OK — tests must hide #wnCard (add_init_script with CSS), demo_test then still 47/1/0.

- DECIDED 16 Nov: law updates stay with the Claude daily scheduled task only. GitHub/Gemini/Google-News/govt-site search was built, then fully removed at his request — do not propose it again unless he asks.
- gr module (17 Nov; on the site after his OK incl. 86B): 🧮 GST check button on GSTR-3B / GSTR-1 entries. Slots: firm working Excel, GSTR-1 PDF, GSTR-3B PDF (portal, text), GSTR-2B Excel (portal). Totals head-wise: sales W/R1/3B 3.1(a)+(b); R1 HSN vs invoices; RCM payable vs 3.1(d); ITC impg W/2B/4A1; other ITC W/2B(less CN)/4A5; RCM ITC 4A3; reversal 4B; net 4C; 3B ITC above 2B; 2B not-available vs 4D2; GSTIN/month mismatch. Tolerance ₹[amt]. Record per client+GSTIN+period in collection gst_recon. Working names per firm in settings/gst_work (⚙ picker lists labels from the uploaded sheet); defaults = Mukesh's format (SALES / PURCHASES AS PER GSTR 2-B / IMPG BILLS / RCM Details / GROSS TOTAL / summary block "Portal GST 3B Table"). Multi-GSTIN workbook: sheet picked by state code (MH/HR...) or dropdown. Tested on his real Sep-26 files (ABC MH: all 9 checks matched); real files NOT in repo (client data). Not done: cash paid (6.1) vs working, bill-by-bill 2B match.
- Rule 86B (17 Nov, he wants it watched closely): first card in GST check. tv = 3B 3.1(a) (or working sales); >₹[amt] → 1% of 3.1(a) tax vs cash paid in 3B 6.1 part (A) (RCM excluded). Exceptions: per-client party.gst86b (it / rz / ri / gv) picked in the sheet; cumulative "cash so far this FY ≥1%" computed from uploaded 3Bs only. Notes for Rule 88C (R1 vs 3B tax) and 88D (ITC above 2B). Verified on a real filed 3B (required and paid matched).
- GST risk checks added 17 Nov (Claude app first): RCM ITC 4A3 ≤ 3.1(d); RCM tax paid in cash 6.1(B) ≥ 3.1(d); ITC in 2B not taken (warn, 16(4) reminder); Sec 16(4) — previous-FY bills in the working's 2B section (date column configurable "date"), deadline 30 Nov of next FY vs 3B ARN date / today; late filing of 3B (item due date) and GSTR-1 (item or 11th of next month) from ARN dates with late-fee (₹[amt]/day) and 18% interest estimates. Not possible with current files: Rule 37/37A (supplier payment / supplier 3B), 17(5) blocked credit, 3.2 inter-state B2C, e-invoice IRN.
- More GST checks 17 Nov (Claude app first): 2B "ITC Reversal" (Rule 37A) vs 3B 4(B)(2); Rule 42/43 warn when 3.1(c)+(e) > 0 and 4(B)(1) = 0; from the 2B B2B invoice list (stored as b2.inv, max 3000, non-RCM, availability Yes): Sec 16(4) previous-FY bills (used when the working has none), Rule 37 bills older than 180 days before 3B ARN date / today (warn: verify payment), Sec 17(5) review by supplier-name keywords (hotel, food, club, insurance, motor/car, construction, uber/cab…; heuristic, warn only).
- Optional extra files in GST check (17 Nov, Claude app first): payment register / creditor ledger (bill no + payment date → Rule 37: 2B bills >180 days unpaid / paid after 180 days = ✖), Tally purchase register (bill no + ledger name or HSN + tax → Sec 17(5) by ledger keywords / HSN 8703, 8711, 996331, 996332, 9954, 997132, 997133), IRP e-invoice list (doc no + IRN/Ack → every B2B sales bill in the working must have one; only if client ticked "e-invoice applies" = party.einv). Readers find the header row by the firm's column names (grTable, same ⚙ names incl. invno, gst, pname, payDate, ledger, hsn, irn). Tested only on synthetic registers built from the Sep-26 bills (not committed).

- 17 Nov: all GST check additions (RCM, 16(4), late filing, 37A, 42/43, 37, 17(5), extra registers, e-invoice) pushed to the site after his OK.
## State at end of chat 2 (17 Nov 2026)
- Claude app (artifact) latest version: 1794912872-91b5 — same code as the site (site pushed 17 Nov after his OK). Always get_artifact for the live version before publishing.
- Repo is the single source of truth: edit _dev/index.html (+ modules/*.js copy), test, publish to artifact, then after his OK: cd _dev/site && python3 build.py → copy out/index.html to root → commit → push.
- Tests here: Playwright + /home/claude/tests/npm (pdfjs-dist 3.11.174, xlsx 0.18.5) — reinstall in a new sandbox. Hide #wnCard in tests. demo_test should give "47 ठीक · 1 देखें · 0 दिक्कत".
- What's-new card: add a new entry at the top of WHATS_NEW (in modules/fp_module.js + index.html) for each visible change.
- He works by voice a lot; replies short, simple Hindi, numbered steps with exact button names. He is credit-conscious: one task per chat, avoid needless searches/reads.

## NEXT (agreed 17 Nov): TDS check, then ITR check — "same as GST check"
Approach that worked for GST: ask him for REAL sample files of one client, read them, build parsers for the exact portal formats, keep the firm's own working format configurable (⚙ names), compare totals + rule checks, test on his files (never commit client files), artifact first, site after OK.
- TDS (extend existing tr module, collection tds_recon): files he was asked for — TDS working Excel, filed 26Q/24Q evidence (FVU .txt / Form 27A / TRACES statement status), TRACES justification report / default summary, challan 281 PDFs. Checks to build: working ↔ return ↔ challans; interest 201(1A) late deduction 1% / late deposit 1.5% per month; 234E ₹[amt]/day (capped at TDS amount); 271H; 206AA no-PAN 20%; 206AB; short deduction by section rate; TRACES defaults; due dates (7th, March 30 Apr; returns 31 Jul/31 Oct/31 Jan/31 May).
- ITR (new): files — ITR JSON or PDF + computation, 26AS and AIS/TIS (PDF/JSON), Form 16/16A, advance-tax / self-assessment challans. Checks: 26AS/AIS income and TDS vs ITR; 234A/234B/234C; 234F late fee; 44AB audit applicability; loss carry-forward only if filed by due date; 43B(h) MSME payments; 40(a)(ia); tax year vs AY (Income-tax Act 2025 from FY 2026-27). Reuse the at (advance-tax) module where possible.

## Update 19 Nov 2026 (chat 3) — on artifact and site
- Record-filing sheet shows state + GSTIN + period big (fileHead); warns when a client has several GSTINs. If the proof's GSTIN belongs to another entry of the same return+period, a green box offers "attach to <state> entry" (altEntryFor; openFile(id, preFiles) pre-selects the file via DataTransfer).
- 🧾 "Challan / proof from portal" button on every entry (pp module at end of index.html): portal login link, login ID (GSTIN/PAN/TAN/PF/ESI/CIN/IEC) copy, vault login copy (pwGate + vLogAct), menu path and what to download per kind, then openFile. App cannot log in to portals itself.
- Safe delete: Delete removed from the detail row; now a small link at the bottom of Edit, needs a tick. deleteItem is a SOFT delete (deleted/deletedAt/deletedBy) → trashItems; restore / delete permanently (admin, two presses) in 👥 Team tab. genKey "have" sets include trash so deleted generated entries are not recreated. Per-proof "✕ Remove file" (removedProofs kept). Texts in I18N hi/en/zh (dl*, rp* keys); history keys rmproof/del/restore.
- Data fix in the artifact db: ABC Haryana GSTR-3B Oct 2026 (doc l9b2iiucun7ehms7e0k7) given ARN AA0610266454971 + filing 19/11/2026, status filed_noproof — he must re-upload the PDF.
- 19 Nov later: ARN read from PDFs now any 2-letter prefix ([A-Z]{2}+12 digits+char) — Maharashtra GST ARNs start "AB", old pattern only took "AA", so ARN stayed blank → "proof pending". File-password boxes are type=text with -webkit-text-security (Chrome was autofilling the site login: e-mail into ARN, password into file password). arnOk() rejects e-mails/junk as ARN; autofilled values are wiped after open. Add-proof and Edit sheets list the proofs already attached.

### Update 19 Nov 2026 (chat 3) — figures inside proof (🔢)
- New module (just before the trash module): wraps `checkFiles`. For GSTR-1 / GSTR-3B PDF proofs it parses the figures with `grParse3B`/`grParse1`, and adds rows to the proof-check table: sales taxable value + tax vs the other return (from gst_recon rec or the other entry's proof via blobGet; tolerance ₹[amt]) and vs the 🧮 working; for 3B also RCM 3.1(d), net ITC 4(C), cash 6.1 (info only). Parsed figures are saved to `gst_recon` (same key as 🧮 GST check).
- A figure mismatch shows ✖ rows but does not block saving the proof (the file still belongs to the entry).
- Tested only on synthetic reportlab PDFs (pdf.js merges headers if columns are too close); parsers were earlier verified on real Sep-26 portal files.

### Update 23 Nov 2026 — firm self-setup (site only, no rules change)
- 👤 menu (firm owner / admin, not when expired): **🏢 फ़र्म की जानकारी** — firm edits its own name + phone (`firms/{fid}` update; rules already allow `name`,`phone`). **🚀 शुरुआत के कदम** — getting-started checklist.
- Checklist pops once ~2.5 s after login for a new firm's owner/admin (not the provider's own firm `first:true`), until "Don't show again" or all steps done. Steps tick themselves: firm name checked (`settings/onboard.nameOk`), first client (`parties`), team (members>1 or invites), vault master password (`vault/meta`), optional backup import (manual ✔ → `impOk`). State in `firms/{fid}/settings/onboard`.
- Tested on the fake Firebase with site2_test (+ onboarding checks; the test needed the What's-new card removed in `login()` — it intercepts clicks). Not tested on real Firebase.

### Update 23 Nov 2026 — security fixes, reload log-out, 🔄 update button
- Rules (handed to him as full text, **publish status: ask him**): `config/app` create closed (`if false`), update only by super and `owner` unchanged → no email in rules; new `billing/{fid}` provider-only; `invidx` update needs admin of both old and new fid; firm self-create limited to the signup fields (no plan/features/trial dates).
- Code: provider payment notes moved from `firms/{fid}.pays` (readable by the firm) to `billing/{fid}` (moved automatically when the 🛠 panel opens; firm's `pays` set to []). `config/app.ownerEmail` blanked on super login and no longer written. Firm names escaped in gate/menu HTML.
- 4 page loads within 60 s → sign out with message (`localStorage.__site_rl`). Top-left **🔄 अपडेट** button reloads a fresh copy (`?v=` removed after load) and does not count.
- Checked and fine: vault items AES-GCM 256 with PBKDF2-SHA256 250k (username/password/notes all encrypted), file passwords only stored encrypted. Not fixed: in-firm role limits (junior/viewer) are UI-only except viewer/expired writes; no automatic backups on Spark (firms should use 📦 backup); legacy top-level data copy still present (super-only).
- OTP login asked for: phone SMS needs Blaze; email = link only, 5/day on Spark. Waiting for his decision.
- fakefb.js: `sessionStorage.fakeAuto` keeps the fake sign-in across reloads (for reload tests).

### Update 23 Nov 2026 — 📒 Accounts (bk), part 1 (artifact v74 + site)
- Module `bk` at the end of the script (before `paintStatic();render();init();`). Nav button `#nBk` / section `#bk` added by code; `show` and `paintStatic` wrapped.
- Data: `bk_books/{pid}` {name,gstin,st,fy0,cs:{fy},L:{id:{n,g,op:{fy:signed},gstin,st,del}}}; `bk_vm/{pid}_{fy}_{mm}[_k]` {pid,fy,ym,v:{id:{d,t,no,nar,ln:[{l,a}],gst,by,at,del}}} — one doc per client-month (≤700 KB then a new part) so a year opens with ~12 reads. a>0 Dr, a<0 Cr. Deletes are tombstones (`del:true`); newest `at` wins when a voucher moved month.
- Writes go through `bkMerge`: site = `set(...,{merge:true})` (deep merge), Claude db = `update` (deep merge) / `set` when new, local = deep merge in localStorage `compliance_bk_v1`.
- 26 Tally groups (`BK_G`), default ledgers (`BK_DEF`), vouchers pay/rcpt/contra/jrnl/sales/purch/cn/dn; invoices compute GST (IGST if party state ≠ book state) + round off; `gst` block saved on the voucher (party GSTIN, state, items, inter) for GSTR-1/3B later.
- Reports: day book, ledger, TB, trading+P&L (closing stock per FY), BS, ledger list, Excel, carry-forward to FY+1.
- No rules change needed (firm sub-collections). Not in 🧩 services catalog yet (always visible).
- Next asked: client's own login (role limited to own books), GSTR-1/3B from vouchers, invoice print, outstanding, cash/bank book.
- fakefb.js: `where('==')` now filters, `set merge` deep-merges like Firestore.

### Update 23 Nov 2026 — 📒 Accounts part 2: GST returns + outstanding (artifact v75 + site)
- Tabs `gst` and `out` added (module after bk part 1; wraps bkTab/bkWire/bkOpen). `bkGst(per)` per = y / q1..q4 / mMM: GSTR-3B 3.1(a), 3.1(c) (0% items), 4(A)(5) from purchases, 4(B) from debit notes (= purchase returns in these books), 4(C), 6.1 cash estimate with set-off order IGST→I,C,S; CGST→C,I; SGST→S,I. GSTR-1: B2B (party GSTIN), B2CL (inter-state, unregistered, invoice value > ₹[amt]), B2CS by POS+rate, CDNR / CDNUR (credit notes = sales returns), rate summary. GST Excel (sheets GSTR-3B, b2b, b2cl, b2cs, cdn).
- Outstanding: debtors / creditors balances with last bill date.
- Agreed weekly plan with him: week 2 client's own login (role limited to own books; rules change), week 3 invoice print + HSN + Tally/Excel import, week 4 bank reconciliation + books ↔ 🧮 GST check. Later on his decision: OTP (Blaze), privacy/terms, online payment.

### Update 23 Nov 2026 — 📒 Accounts part 3: inventory, HSN, bill details, invoice print (artifact v77 + site)
- He wants to give the app free to one client for feedback. Decision: the client gets **its own firm ID** on the site (like ABC) → sees only its data; so no separate client-role login was built. Books dropdown has **"🏢 अपनी फ़र्म की किताबें"** (pid `_self`, name from `__site.firm.name`).
- Items: `bk_books/{pid}.I` {n,hsn,u (UQC),r,op:{fy:{q,v}},del}; bill item lines carry `it,q,p`; stock = weighted average cost (opening + purchases − debit notes) ; sales / credit notes move qty only. When items exist, closing stock and opening stock in P&L/BS come from items (`bkStock`), manual closing-stock box hidden. Item opening values are mirrored into the "stock" ledger's opening (`bkSyncStockLedger`). Carry-forward also moves item qty/value.
- 📦 स्टॉक tab (summary + item form with movements), HSN summary in GST tab and GST Excel `hsn` sheet.
- `bk_books.info` {name,addr,ph,em,bank,ac,ifsc,pre,terms} via "🏢 बिल की जानकारी"; invoice no default = (CN/)+prefix+voucher no; ledger `addr`.
- 🖨 Print: overlay `#bkPrint` + @media print CSS (window.print) and "download file" (standalone HTML that prints itself). Amount in words Indian (`bkWords`). Note: build.py asserts one literal `<body>` — the downloaded-HTML template builds the tag with `"bo"+"dy"`.

### Update 23 Nov 2026 — two parts: 🗂 Compliance / 📒 Accounts (artifact v78 + site)
- Module `part` at the end. Switch `#partBar` above the nav (only when the firm has both parts). Accounts part: nav shows only 👥 टीम, `#bk` is the screen, title "हिसाब-किताब", search and "+ new client" hidden (CSS class `.partHide`). Last part remembered in localStorage `__part`.
- Provider controls per firm in 🧩 services: new mods `m_cmp`, `m_bk` (first two in FTM). They default to ON when a firm's features map lacks them (old firms keep both) and never come as "🆕 updates". shim panel `isOn` also defaults them to ticked.
- Accounts-only firm: opens straight into "🏢 अपनी फ़र्म की किताबें" (`_self`).
- For a free client: provider → 🧩 services → untick "🗂 Compliance (whole part)" → they get only Accounts.

### Update 23 Nov 2026 — Accounts menu (artifact v79 + site)
- `bkMenu()` replaces the old action buttons / tab chips: Vouchers (8 types, `.bkVt` → `bkNewOf(t)`), Reports (`.bkTab`), Masters (`.bkMk` led/item/info/xl). CSS `#bkCss`: phone = 4-column voucher grid + horizontally scrolling chips; ≥900px = sticky left column 250px, `body.partBk main{max-width:1320px}`.
- Tally keys when the books are open and no sheet is open: F4 contra, F5 payment, F6 receipt, F7 journal, F8 sales, F9 purchase, Ctrl+F8 credit note, Ctrl+F9 debit note.
- Old ids `#bkNewV/#bkNewL/#bkXl/#bkInfo` no longer exist (tests updated to the menu classes).

### Update 23 Nov 2026 — accounts dashboard, compliance toolbar (artifact v80 + site)
- Accounts open on tab `home` (`bkHomeHtml`): 8 cards (sales, purchases, net profit, cash+bank, to receive, to pay, GST cash this month via `bkGst("m"+mm)`, stock) → click opens the report; monthly sales vs purchases bars (CSS); recent 8 vouchers; top 5 receivables.
- Compliance dashboard: `#mineT` ("Only my work") and the "records incomplete → Complete" warning are moved into `#dashTools` right under the date line (render wrapper moves the DOM nodes).
- Desktop width: `main` max 1200px from 1100px wide; accounts part 1320px.

### Update 23 Nov 2026 — client portals (artifact v81 + site) — RULES CHANGE handed to him (brands)
- `/<slug>` (e.g. /abc): GitHub Pages serves root `404.html` → redirects to `/?f=<slug>`; shim reads `f`, `history.replaceState` back to `/<slug>`, loads `brands/{slug}` {fid,name,tag,color} **before login** (rules: read true, write super only) and paints the login box (name, tagline, colour), `--brand`, page title; app title = brand name · part.
- Branded portal admits only members of `brand.fid` (super-admin passes). Others get "not on this portal's team" (+ link to main site if they have another firm). New people need an invite from that firm.
- Provider panel per firm: **🎨 पोर्टल** — slug (2–30 a-z0-9-, reserved: index/404/admin/login/www/api), name, tagline, colour; copy link; turn off. Firm doc gets `portal: slug`.
- Rules now = previous + `match /brands/{slug} { allow read: if true; allow write: if isSuper(); }`. **He published them on 23 Nov 2026 17:26 IST** (this text = `_dev/site/firestore.rules`).

### Update 24 Nov 2026 — registers, invoice format, quick add (artifact v82 + site)
- Menu vouchers now open a **register** (tab `reg`, `bk.rt` type, `bk.rp` period, `bk.rq` search) with list + totals and a big "＋ New …" button (`#bkRegNew`); F-keys still open a new voucher directly.
- Bill form: party input uses its own list (`#bkDlP`: debtors/creditors/cash/bank) + "＋ नया ग्राहक/सप्लायर" (`bkLForm(null,after,{n,g})`, returns to the bill with the party set) + info line (GSTIN, state, IGST or CGST+SGST). Item row: "＋" new item (`bkIForm(null,after,{n})`), info line `bkItemInfo` (HSN, GST %, unit, stock; ⚠ HSN missing / GST % differs). Line ledger list `#bkDlS` (sales/purchase/income/expense/fixed assets).
- Invoice number format in `bk_books.info.fmt` ({FY}, {YYYY}, {N}, {N3}…) + `info.start` (first sales number); "⚙ नंबर का फ़ॉर्मेट" in the bill. `bkInvNo` reassigned in part 4. `bkGrab` exposes the bill form's reader.

### Fix 24 Nov 2026 — portal stuck on "लॉगिन हो रहा है…"
- He reported /abc stuck at "Signing in…" (real site; not reproducible on the fake). Suspected: the brand was read through the Firestore SDK **before** sign-in (with multi-tab persistence), so the SDK had to switch user mid-flight. Now the brand is read with a plain REST `fetch` (`firestore.googleapis.com/v1/projects/<id>/databases/(default)/documents/brands/<slug>?key=<apiKey>`, public read rule), 6 s timeout.
- Watchdog: if still "Signing in…" after 25 s → message (close other tabs of the site, button to sign out and retry). admit() errors now show on the gate instead of hanging.
- Not verified on the real site from here (sandbox can't reach Firestore). Ask him to retry.
- Portal login page has a small link "🛠 एडमिन लॉगिन (मुख्य साइट)" → `/`.
- On a portal, if the signed-in ID is a member of `brand.fid` (members doc exists) that firm opens, even when the ID's main firm (`users.firm`) is another; `users.firm` is NOT overwritten in that case. So Mukesh, once added to ABC's 👥 Team, opens ABC from /abc and his own firm from `/`. A super-admin who is not on that team opens his own firm (with the portal look).

### Update 24 Nov 2026 — provider adds clients ahead (RULES CHANGE handed over: firmInvites + invited firm create)
- 🛠 फ़र्में → "👥 नए क्लाइंट" box → **＋ नया क्लाइंट जोड़ें**: firm name, client email (login ID), phone, plan (demo 30 days / paid until date / ♾ free forever), parts (🗂 / 📒 → `features.m_cmp/m_bk`), optional portal name. Saved to `firmInvites/{email}`; list of not-yet-signed-up invites with "📋 संदेश" (copies a WhatsApp/email text with link + steps) and ✖.
- Portal chosen at invite: `brands/{slug}` created at once with `fid:""` (look works, no team restriction yet); when the provider next opens 🛠 फ़र्में, firms with `portalWanted` get `portal` and the brand's `fid` filled.
- Client side (admit): no firm + `firmInvites/{email}` exists → creates `firms/{uid}` with the invite's status / dates / plan / features (`fromInvite:true`, `portalWanted`), owner member admin, `users.firm`, deletes the invite → opens straight in (no approval).
- **Published by him 24 Nov 2026 13:26 IST.** Rules: new `match /firmInvites/{email}` (read: super or that email; create/update: super; delete: super or that email) and firm create also allowed when `invitedFirm()` (keys limited; status, trialEndsMs, plan, features, name, portalWanted must equal the invite).

### Fix 24 Nov 2026 (2) — sign-in still timing out on the real site
- After the watchdog fix he saw "⏳ लॉगिन में बहुत देर…" (main title, so the main site too). Most likely cause: Firestore's streaming connection blocked/slow on his network or a browser extension → `set()` promises wait for the server forever (reads fall back after ~10 s).
- Now: `experimentalAutoDetectLongPolling:true` in `fs.settings`; sign-in writes that are not needed to open (users name/email, members name, config ownerEmail) are fire-and-forget via `W()`; reads wrapped in `R()` (15 s timeout); `step` marker shown in the watchdog message as `[token|user|config|firm|portal|invite|open|member…]` (+ "offline"). Ask him for that bracket text if it still stops.

### Update 26 Nov 2026 — 🔄 Tally (file based) (artifact v83 + site)
- Accounts → Masters → **🔄 Tally** (`bkTallyForm`). No live link (Tally's port 9000 can't be reached from an https site and sends no CORS) — files only.
- **Export** `bkTallyXml(opt)`: two files "Tally-1-Masters-*.xml" (UNIT, STOCKITEM with HSN/GST rates if "with stock items", LEDGER with Tally reserved group names `BK_TALLY_G`, GSTIN/registration type/state/address, GST duty head for GST ledgers, opening balance) and "Tally-2-Vouchers-*.xml" (date range; accounting view by default, invoice view with ALLINVENTORYENTRIES when "with stock items"; Dr amounts negative as in Tally; bill allocation New Ref for party in sales/purchase). Not tested inside a real Tally here — only well-formedness and sign conventions vs Tally's own export format.
- **Import** `bkReadXml` (UTF-16/UTF-8, strips &#4; control entities) + `bkTallyParse`: GROUP chain → our group (`BK_TALLY_GR`, unknown → Suspense), LEDGER (opening, GSTIN, state, address), STOCKITEM (unit→UQC, HSN, IGST rate, opening), VOUCHER (types by name; stock journal / memo / orders / notes / payroll skipped; cancelled / optional skipped). Only vouchers of the selected FY; dedupe key `tk` = GUID or type|no|date. Ledgers missing from the file → Suspense. GST block rebuilt from tax ledgers (`bkTallyGst`: rate snapped to standard slabs, IGST ⇒ inter-state). Vouchers written in month docs, ≤300 per write.

### Update 26 Nov 2026 (2) — 🟢 Tally LIVE (artifact v84 + site)
- He wanted it "live", not files. Browser can't call Tally (:9000 sends no CORS) → **Tally-Connector.bat** (downloaded from 🔄 Tally box; .bat with embedded PowerShell after `#PS#`, `HttpListener` on http://localhost:9100, only Origin = mukeshcompliances.github.io (+ the page's own https origin), adds CORS + `Access-Control-Allow-Private-Network`, forwards POST body to http://localhost:9000). Never run on Windows by me — only a fake Tally/connector in node (`/tmp/claude-0/faketally.js`).
- `tlSync`: push masters made here (`L/I` without `src:"tally"` and without `tp`; skips "Cash", "Profit & Loss A/c") → push vouchers with `REMOTEID` = `mcbk-<id>` (or Tally GUID for vouchers that came from Tally), ACTION Create / Alter (when `at > tpAt`) / Delete (deleted here and had `tpAt`) → pull Groups/Ledgers/StockItems collections + Day Book of the FY (skips REMOTEID/GUID `mcbk-…`), new vouchers + those whose ALTERID changed (`ta`). Marks: voucher `tpAt`, `tk` (GUID), `ta` (ALTERID), `src:"tally"`; editing keeps these fields (save copies them).
- Settings per computer in localStorage `__tl_<pid>` {co, dir both/pull/push, auto}; auto every 3 min while the page is visible. Menu label shows 🟢/🔴 when auto is on.
- File import now also goes through `bkTallyApply`. bkV/tlAllV tie-break prefers the non-deleted record.
- Works on the website only (claude.ai artifact sandbox blocks localhost). Chrome may ask "allow local network access" once.

### Update 26 Nov 2026 (3) — safe Tally linking, books per GSTIN (artifact v85 + site)
- His worry: Tally has state-wise companies and one owner has several businesses → the app must not mix data.
- **Books per GSTIN**: book id = `pid` for a client's first GSTIN, `pid~<GSTIN>` for its other GSTINs (dropdown shows one entry per GSTIN). Own firm: `_self` plus extra businesses `_self~<gstin or slug>` listed in `bk_meta/self` {books:[{id,name,gstin}]} via "＋ दूसरा बिज़नेस / GSTIN जोड़ें" (`__addself`). `bkPidParts()`.
- **Tally link** stored in the book: `bk_books.tl` {co, gstins, multi, force, at, by} (no longer per computer); global map `bk_meta/tally` {map:{<company>:{pid,name,gstin}|null}} → one Tally company ↔ one book.
- `tlCompanies()` now returns {name, state, gstins} (GSTINs found anywhere in the COMPANY element). `tlCheck`: ok (GSTIN matches) / bad (differs → link only with "I am sure" tick, stored `force`) / warn (no GSTIN in Tally → confirm by name) / block (company linked to other books). `tlGuard` re-checks before every sync (company must be open; mismatch stops unless forced).
- Multi-GSTIN Tally company (`tl.multi`): pushed vouchers carry `<CMPGSTIN>`; pulled / file-imported vouchers with another `CMPGSTIN` are skipped (`bkCgOk`).

### Update 26 Nov 2026 (4) — 🧩 all GSTINs together (artifact v86 + site)
- Dropdown gets `pid~ALL` after a client's GSTIN entries (only when ≥2 GSTINs of one PAN) and `_self~ALL` when own extra businesses exist. `bkConsLoad` reads each member book + its FY month docs (get, not live), keeps books of the most common PAN (others listed as skipped), joins ledgers by name (`c:<name>`) and items (`ci:<name>`), adds openings / closing stock, copies vouchers with remapped ids and "[state] " before the narration.
- Bills (sales / purchase / credit / debit notes) whose party GSTIN is one of the group's own GSTINs are left out (count + sales value shown); ledgers with a group GSTIN are flagged `ib` and their net shown ("should be 0"). Unrealised profit on branch stock is NOT eliminated (said on screen).
- View only: `bkCan()` is false while `bk.cons`; GST tab and Tally button hidden; links on top jump to each GSTIN's own books.

### Update 26 Nov 2026 (5) — businesses vs states; internal branch transfer (artifact v87 + site)
- He rejected dropping branch bills ("law and accounting"): now **nothing is dropped**. `bkReport` wrapper: ledgers whose GSTIN has the same PAN as these books (own GSTIN in single books, member GSTINs in 🧩) and sit in debtors/creditors/current → shown in new group **`br` "शाखा / डिवीज़न (आंतरिक)"** (also a selectable group; Tally "Branch / Divisions"). `R.bOut/R.bIn` = taxable of sales(-cn) / purchases(-dn) with such a party. `bkPlHtml`: "बिक्री (बाहर)" + "🔁 आंतरिक शाखा ट्रांसफ़र — भेजा", "ख़रीद (बाहर से)" + "🔁 … — आया" (gross profit unchanged); in 🧩 a note "sent vs received, difference". GST reports unchanged (branch supplies stay in GSTR-1/3B).
- **Units**: every client / own firm = businesses × GSTINs. `bkUnits(base)` = party GSTINs (main business: `pid`, `pid~GSTIN`) + extra units in `bk_meta/self.books` [{id,pid,biz,name,gstin}] (old own-firm entries without pid/biz = `_self` with biz = name). Add via dropdown "＋ … दूसरा बिज़नेस / राज्य" (`__addunit:<pid>` → `bkUnitForm`); ids `pid~b-<biz>~<GSTIN>` or `pid~<GSTIN>`.
- Views: `pid~ALL` / `pid~ALL~<bizkey>` = 🧩 one business, all its states; `pid~GST~<GSTIN>` = 🧾 one GSTIN across businesses (GST / day book only, `bk.consGst`). Both read-only (`bkCan` false via `bk.cons||bk.consRO`). PAN filter removed (business is explicit now).

### Fix 26 Nov 2026 — "Data could not be loaded (permission-denied)" seen on /abc (Accounts)
- His screenshot (older cached build: dropdown still had part-7/8 labels) showed the main `compliances` listener refused. Cause not found from here (rules allow firm members/owner). Mitigation: on `permission-denied` on the website the page reloads once (`sessionStorage.__pdRetry`, cleared after a good server snapshot); if it fails again the banner stays. Ask him which ID / firm if it repeats.

### Fix 26 Nov 2026 (2) — "Can't reach the data right now" after sign-in (his PC)
- After the reload-retry he got the slow banner (no server snapshot in 10 s) and empty books → the Firestore connection from his browser is not getting data (sign-in reads worked). Likely streaming blocked/buffered (antivirus web-shield / proxy) or a stuck local cache.
- Now `experimentalForceLongPolling:true` (was auto-detect). Banner (slow / load error) on the website has **🧹 कनेक्शन ठीक करें** → `window.__siteFixConn` = `fs.terminate()` + `clearPersistence()` + reload (cloud data untouched).
- If still failing: ask him to try an Incognito window and another browser / network, and whether an antivirus (Quick Heal / K7 / etc.) web protection is on.

### Update 26 Nov 2026 (6) — Tally Bridge extension (Smart App Control blocks the .bat)
- On his PC: TallyPrime **EDU** (Edit Log) with ABC Group Co = "…FY 26-27 - HR" + "…Pvt Ltd - MH 2026-27" from `C:\Users\Mukesh Kumar\Desktop\Tally for Claude - AUdit till Sep-26\New folder`. I set F1 → Settings → Connectivity → Client/Server = **Both**, port 9000 (it was None) and restarted it (license screen → Continue in Educational Mode). Tally's XML server answers (tested from the built-in browser at http://localhost:9000) but sends **no CORS headers**.
- Windows **Smart App Control** blocks the downloaded .bat (and would also put PowerShell in constrained mode) → new **Tally Bridge** MV3 extension in repo `tally-bridge/` + `tally-bridge.zip` (fixed id `flhnehdbaolddadpdckoadkhlamgfobn` from the `key` in manifest; private key NOT in repo). `externally_connectable` only for https://mukeshcompliances.github.io; host permission localhost:9000. `tlPost` tries the extension first (`chrome.runtime.sendMessage(TL_EXT,{xml})`), falls back to the :9100 .bat connector.
- Company GSTINs: TallyPrime keeps them in **TaxUnit** (`GSTREGNUMBER`), not on COMPANY → `tlCompanies` now also asks each company's TaxUnit collection. Verified on his Tally: HR = 06AAACX1234A1Z1, MH = 27AAACX1234A1ZX.
- His Chrome "can't reach data": in a clean browser (built-in pane, ABC ID [client email]) everything loaded (147 compliances, both GSTIN books). Repair button / clear site data advised for his Chrome.

## 26 Nov 2026 — period, ledger search, Tally invoice, opening difference
- Tally live pull crashed on a duplicate ledger name in Tally (HR: "Autotech-Sirmax…") → fixed; sync errors now show the real reason.
- Reports have a 📅 period bar (From–To for Day Book / Ledger / P&L, "As on" for TB / BS / Outstanding / Stock / Dashboard). bkV is cut at the To date only while bkReport runs; P&L for a period = (FY start→To) − (FY start→From−1); ledger opening at From includes earlier entries.
- Ledger report: search box (datalist) instead of a plain list.
- "Difference in opening balances" now counts the opening stock value of items (Tally keeps opening stock outside ledgers; HR & MH ledgers differ exactly by their opening stock).
- Live sync now takes a ledger's Tally opening when ours is empty for that FY (pre-existing ledgers were skipped before).
- Invoice print redone in the TallyPrime layout; optional "More bill details" (order no., e-Way bill, vehicle, IRN, ship-to…) on sales / credit / debit notes, stored in gst.x.
- 🧩 all-states view: ledgers are merged by GSTIN (parties) or by a normalised name (word order, Pvt/Private, Ltd/Limited, A/c ignored), so "CGST Output @9%" and "Output CGST 9%" become one line. A merged ledger shows "How much from each state" (opening / year / balance per state).
- TB / BS / P&L open condensed (groups only, like Tally); tap a group to expand; "Show all ledgers (Detailed)" button.
- Outstanding rebuilt: Debtors / Creditors / Both cards, views Party-wise, Bill-wise (FIFO: payments settle oldest bills first), Ageing (0–30…180+), By due date; credit days, overdue only, sort, search.
- 🔍 Duplicate check report (menu + dashboard warning): same bill no. (sales/CN/DN), same supplier bill no. (purchase), same day+party+amount = likely; same party+amount within 7 days = possible. Period bar applies; not in the merged views.
- 🖨 Print / PDF and ⬇ Excel on every report (Day Book, Ledger, TB, P&L, BS, Outstanding, Stock, Duplicates, registers): prints what is on screen with firm name, GSTIN, report and period; groups printed fully open.
- 🖨 Print voucher on every voucher (Payment / Receipt / Contra / Journal / Purchase in the Tally voucher layout; Sales / CN / DN keep the invoice). Print + Excel also on Dashboard, GST and Ledger list.

## 26 Nov 2026 (eve) — Tally behaviour spec, phase 1 (keyboard & navigation)
Spec from Mukesh (Tally-like behaviour). Split into 5 phases: 1 keyboard/Esc/drill-down (done), 2 voucher entry (bill-wise refs, party details, item/accounting mode), 3 masters (alias, PAN, units, godowns, cost centres, voucher types, chart of accounts), 4 more reports (cash/bank book, group vouchers, monthly summary, BRS, ratios, cash flow, 2B recon), 5 instant two-way Tally sync. We keep our own copy of the books on purpose (clients work on mobile when Tally is off).
Phase 1 (module "Tally-like keyboard & navigation"): bk.nav stack in renderBk (key = pid|tab|led|grp|rt; Esc pops and restores scroll + highlighted row); Up/Down/Enter/Ctrl+Home/End on report rows (.bkLg/.bkV/.bkGh, highlight .bkHi); new tab "grp" = Group Summary (TB/BS/P&L group name → group; ▸ only toggles); Alt+G Go To (reports, registers, ledgers, groups, create voucher; Hindi + English search); voucher form: Ctrl+A save, Esc asks Quit? if changed, Ctrl+Q quit, Alt+D delete, Alt+P print, Alt+C new ledger, Ctrl+R repeat narration, Alt+2 duplicate, PgUp/PgDn previous/next voucher, F4–F9 switch type, Enter moves to next field; reports: F2 period, Alt+F1/Alt+F5 detailed, Alt+P print, Alt+E Excel, Alt+C new ledger, Ctrl+Enter alter ledger. Right-side key bar (#bkKeys, ≥1200px) shows the valid keys; clicking = pressing. Chrome may keep Alt+D / Alt+E for itself on some PCs — the key bar buttons still work.
Phase 2 (voucher entry): bill-wise box in every voucher with a debtor/creditor line (#bwBox; New Ref / Agst Ref / Advance / On Account, credit days on New Ref; ↻ Auto = invoice → New Ref with the bill no., receipt/payment/CN → Agst Ref oldest pending bills first, rest On Account/Advance). Saved as v.bw [{l,tp,ref,a(signed like the ledger line),cd}]; save is blocked if bill-wise total ≠ party amount. Outstanding uses bkPartyBills (refs first, FIFO for the rest; explicit Advance/On Account stays as on-account). Tally pull now fetches BillAllocations (NAME/BILLTYPE/AMOUNT/BILLCREDITPERIOD) into v.bw and re-pulls vouchers that have refs but none stored — NOT yet tested against real Tally (Tally was closed). Ctrl+H accounting invoice mode (hides item/qty/rate), Ctrl+O tax analysis. Party details screen = the existing "More bill details" (gst.x) + place of supply.
Phase 3 (masters): ledger form "More (as in Tally)" — alias (al; bkIdOf matches it), PAN (pan, auto from GSTIN), default credit period (cd, used by bill-wise New Ref and Outstanding due dates), phone/e-mail, bank/a/c/IFSC, maintain bill-by-bill (bwo; off hides the bill-wise box). New "🌳 Chart of Accounts" (tab coa, under Masters) with groups by side → Group Summary. Not done (told Mukesh): godowns, cost centres, custom voucher types, custom units (GST needs UQC units anyway).
Phase 4 (reports): 💵 Cash / Bank Book (cb), 🏧 Bank Reconciliation (brs; bank date per entry stored as v.bd[bankLedgerId], kept when the voucher is edited), ➗ Ratio Analysis (ratio), 🌊 Cash Flow (cf; cash/bank movement split by the other side's group into operating / investing / financing), ledger 📆 Monthly summary (button or Alt+F5; a month opens that month's vouchers, Esc returns), Alt+R hide line / Alt+U unhide / Alt+Shift+U all. Not done yet: funds flow, cheque register, GSTR-2B reconciliation, group vouchers, stock item vouchers / movement analysis, Ctrl+F range filter.
Phase 5 (sync): with "Automatic" on, every user save (voucher with `at`, or ledger/item master change) triggers tlSync 2.5 s later (tlKick; skipped while a sync runs, for bank-date edits and for the tp flags tlPush writes); a sync also runs when the page becomes visible again; the 3-minute pull stays. Tally LINEERRORs are turned into plain Hindi/English (tlPlain). Bill-wise refs (v.bw) go to Tally as BILLALLOCATIONS (bkBwXml) with credit period. Fake-Tally test: link + sync + pull still pass.

## 26 Nov 2026 (eve) — party behaviour & freight
- 👥 Party behaviour (tab party) + a card on top of every customer / supplier ledger (bkPartyStats): business (bills, avg bill, month-wise sparkline), avg days to pay (amount-weighted, from bill date to settlement; refs first, else oldest bill), % paid on time vs credit days (ledger cd / bill-wise cd / 30), pending, overdue, 90+ overdue, returns % (CN for customers, DN for suppliers), freight in their bills, last bill / payment, rating 🟢 on time / 🟡 a little late / 🟠 late / 🔴 very late or risky (≥50% of dues 90+ days overdue). Sort by business / slowest / overdue / returns.
- 🚚 Freight analysis (tab frt): freight ledgers auto-detected by name (freight, cartage, transport, loading, courier, bhada…) or chosen via ⚙ (stored bk_books.fr {lid:1|0|null}); paid / recovered / net, % of sales and purchases, month-wise, ledger-wise, customer-wise (outward) and supplier-wise (inward) with % of bill value and per bill, transporter-wise (who was paid), bills with unusually high freight (> 2× average or average + 3 points), freight booked apart from bills.
- Freight is now split: 📤 Sales freight (outward) and 📥 Purchase freight (inward) are shown separately and never added together. Side per entry: voucher "Freight for" (v.fq.dir) → linked bill (sales/CN = out, purchase/DN = in; bill found from the invoice itself, v.fq.ref, or a bill no. inside the narration) → ledger setting in ⚙ (bk_books.fr: "in"/"out"/1 auto/0 not freight) → ledger name (inward/outward) → group (purchase/direct exp = in, sales/income = out) → party type; entries with no side are listed as a warning and left out of both. Weight per entry: v.fq.kg → linked bill's item qty (KGS/GMS/TON → kg) → "1000 kg / 2 MT / 5 qtl" in the narration. Non-bill vouchers with a freight ledger get a "🚚 Freight details" box (side, bill no., weight kg, transporter) saved as v.fq.
- 📊 Rate analysis (tab rate): Sales rate / Purchase rate (₹ per kg or per unit, from invoice items) and Sales freight ₹/kg / Purchase freight ₹/kg; by party / item / transporter / all; order-wise (with % vs that party's average) or month / quarter / half-year / year matrix (weighted: total ₹ ÷ total qty, ▲▼ change vs previous column, row "average of all"); item and unit filters.

## 27 Nov 2026 — 📈 Monthly MIS report (tab mis)
Built from Mukesh's "Monthly Finance Analysis – Oct-26" Excel (the client file is NOT in the repo). Month picker; trends from FY start to the chosen month (cumulative bkReport per month end, differences = month figures). Sections: 1 Sales (sales, kg, ₹/kg, MoM trends; PBT; cost ₹/kg vs sales ₹/kg = (sales+direct inc−GP)/kg), 2 Customers (top 25 by sales sorted by GP% — GP = sale − qty × item avg cost; outstanding; all customers' payment behaviour from bkPartyStats), 3 Party-wise sales freight ₹/kg by month with transporter, 4 AR (debtor debits, closing OS, change, collections = debtor credits except CN, DSO = OS ÷ month debits × days; ageing by overdue 0/1–15/16–30/31–45/46–60/60+), 5 Purchases (kg, ₹, ₹/kg; product-wise), 6 Inventory (in/out kg & ₹[amt]closing kg & ₹[amt]product-wise, stock cover days), 7 Expenses (direct+indirect expense ledgers grouped into heads by name: salary, freight, fixed office, office, travel, sales promo, financial, import, legal, others; vs average of earlier months; biggest ledgers), 8 GST (output tax on sales bills, ITC on purchase bills, cash paid to GST ledgers from bank/cash; per state via the "[06]" narration prefix in 🧩 views; state-wise taxable sales), 9 P&L month-wise + FY to date (GP%, net margin, sales freight ₹/kg), 10 Balance sheet last month end vs this month end + key ratios. Auto insight bullets per section; 📝 notes per section saved in bk_books.mis[YYYY-MM][sec]. Excel = one sheet per section with the original sheet names; print opens all sections and prints the notes.

## 27 Nov 2026 — stock fixes, From–To everywhere, MIS range + charts, PDF / Excel with charts
- Stock: bkStock rewritten — item units normalised (Tally Kg/Kgs/MT/Qtl → KGS/TON/QTL; BK_WT knows the aliases), stock-only movements v.inv [{it,q(+in/−out),v}] counted (for stock journals later), average cost falls back to opening rate / last purchase rate when nothing came in (before: 0 → GP overstated), negative items flagged. Stock tab is now a Tally Stock Summary for the period: opening at From, inwards (qty, ₹), outwards (qty, ₹ at cost), closing qty / rate / value, with a warning listing items below zero.
- Period bar: From–To on every report; only Balance Sheet, Outstanding and Dashboard are "As on". Trial Balance has "Show opening + transactions" (opening at From, Dr, Cr, closing).
- MIS: From month + To month; all tables, totals ("chosen months") and customers / product purchases / freight follow the range; charts (plain SVG, bkChart) in Sales (sales + ₹/kg, PBT, sales vs cost ₹/kg), AR (outstanding, collections, DSO), Purchases, Inventory, Expenses (stacked by head), GST, P&L (sales, GP, GP %, NP %).
- ⬇ PDF on every report: real PDF file (html2pdf.js 0.10.1 from cdnjs) of the print view; landscape for wide reports and MIS. MIS ⬇ Excel uses ExcelJS 4.4.0 (cdnjs) with the charts placed as pictures under each table (falls back to the plain SheetJS Excel if ExcelJS can't load).
- NOT done yet: stock journals / inventory in journals from Tally (needs checking against live Tally — Tally was not answering on 27 Nov).
- 27 Nov (live check on ABC HR): stock was wrong because (1) Tally unit "KG" became "OTH" (now normalised, and existing items get the right unit on the next pull) and (2) stock that comes in through Journals with items (branch / import transfers) and Stock Journals was never read. Parser now reads every inventory entry (ALLINVENTORYENTRIES with ISDEEMEDPOSITIVE, INVENTORYENTRIESIN/OUT) into rec.inv for non-invoice vouchers; Stock Journals come in as t "stj" (no ledger lines); the next live pull re-pulls journals that have items. Checked against live Tally on HR: CA50 closing 950 kg = Tally; negative items fell from 14 to 5 small ones. MIS inventory counts these in/out movements too. Mukesh's "Base of Reports" works out GP from batch-wise warehouse cost; ours uses Tally's average cost — told him.
- MIS aligned with the Oct-26 Excel: payment ratings Pay Early / Minor Delay (1–15) / Moderate Delay (16–30) / Slow Payer (31–60) / Chronic late payer 60+ with paid invoices and total paid; freight "Monthly pattern" column; GST state share %; P&L lines Sales Volume, Sales, Other Revenue, Purchase, Sales Cost, Import Charges, Main Business Profit, Expense (Total) + heads, Net Profit before Tax, Income Tax (ledgers named income tax / provision for tax…), Net Profit, unit freight, GP margin, net margin; BS by ledger sign (debtor credit balances → other payable, creditor debit balances → advance to suppliers) with the Excel line names, ratios with change, and current assets / liabilities mix %.
- MIS net sales like the Excel: sales to own branches (party in Branch group or same PAN) are taken out of sales / purchases (GP/NP adjusted by branch purchase − branch sale), and a "purchase" from a customer (debtor party — e.g. DDEV return booked as purchase on 28-Oct) is treated as a sales return (off sales, off purchases, off kg, off that customer). Checked on live ABC: Oct gross 3.73 Cr − DDEV [amt] = Excel net 2.78 Cr.
- 🧩 merged view now carries v.inv (stock-only movements) and v.bw (bill-wise refs) of each state (item / ledger ids remapped); before, journal/stock-journal stock was lost in the merged view.
- Stock drill like Tally: Stock Summary row → item Monthly Summary (opening, inwards qty/value, outwards qty/value at avg cost, closing qty/value per month) → month → Stock Item Vouchers (date, party, type, no., in, out, running closing) → voucher; Esc goes back each level; Ctrl+Enter alters the item. Tab "itm", bk.item / bk.itmM in the nav key.
- MIS April trend uses last FY March (bkLoadPrevMar loads fy−1 month docs of the book / merged members, same net-sales rules); if last FY is not in the system a note says to pick that FY and sync from Tally.
- Stock groups (Tally StockGroup NAME/PARENT → bk_books.SGL as "name\u0001parent" strings; item.sg) → Stock Summary grouped like Tally with group totals (▾/▸, expand all / groups only). Batches: every inventory line keeps BATCHALLOCATIONS as rec.bat [{it,b,g,q(+in/−out),v}] (re-pulled when missing); Stock Summary "Show batch-wise", item screen "Batch-wise" (opening without batch details is spread to batches that went out more than came in, at the opening rate); MIS customer GP uses the batch cost (inward amount ÷ qty of that batch).
- 27 Nov 2026: live ABC books got Tally stock groups (HR 4, MH 2; item `sg` on 105 + 12 items) and batch lines (`bat` on 128 HR + 39 MH vouchers, matched by Tally GUID `tk`). Merged view now carries item `sg` (bkConsLoad). Live check HR Stock Summary: Batteries 10,390 kg / ₹[amt], Plastics 8,056.5 kg (Non-Active 2,947 kg, Open Samples 94.5 kg), grand total closing ₹[amt]; batch-wise view shows "Opening (no batch details)" for opening stock (Tally does not export opening batches).
- Seen while testing: a second, logged-out tab of the site on the same browser made the logged-in tab fail with permission-denied on `config/app` (Firestore multi-tab persistence). Closing the other tab + reload fixed it. Not changed in code.
- 27 Nov 2026 (2): HSN like Tally — items whose HSN is "As per Company/Stock Group" now get it: parser takes the last non-empty item HSNCODE, falls back to the voucher line GSTHSNNAME, and stores the company default (`book.hsnDef`, most common voucher HSN with HSNSOURCETYPE=Company, ABC = 38249900); in memory every item without HSN shows the company HSN (`hsnC` flag, "company HSN, as in Tally"). tlPull fetches HSNDETAILS + GSTHSNName. Item monthly summary like Tally: outwards at bill value, closing at running average, qty blank for future months. Voucher entry opens wide (Tally-like one line per item with column heads; key bar kept clear). All-states view: voucher is view-only with a "Change / new entry — <state> books" button that opens it in its own books.
- Found: CA80B Sep inward 3,600 kg is MH journal JV/26-27/SEP/1 — in our MH book without inventory; MH Tally now has 446 vouchers vs 306 here.
- 27 Nov 2026 (3) — ROOT CAUSE of "MH Tally copy only Apr–Jul": Tally XML carries undeclared namespace tags (`<UDF:USERDESCRIPTION.LIST>`); the browser XML parser stopped there, so every voucher after that point was silently dropped (MH: 171 of 442). `bkXmlNs` now renames `X:Y` tags to `X_Y` (tlDoc + file import). Custom voucher types resolved through the VoucherType masters (`MCVTypes` fetch, NAME→PARENT chain) plus names "Jrnl…"/"JV"; Payroll counts as journal when it has ledger lines; Attendance skipped. MH had 131 "Jrnl - Branch" vouchers never imported.
- 27 Nov 2026 (4): live re-import with the fixed parser — MH +134 vouchers (131 "Jrnl - Branch", 3 Payroll) +126 ledgers; HR +13 Payroll, 53 item HSN. Closing value batch by batch like Tally (`bkBatchClose`: when batch rows reconcile to the item's qty and none negative, closing ₹ = Σ batch qty × batch inward rate; used in bkStock and the item monthly summary). Godown "" and "Main Location" treated as one (`bkGdn`). Live check CA80B (all states): every month's in/out qty and ₹ = Tally Stock Item Monthly Summary; Nov closing 1,060 kg — batch value computes to ₹[amt] = Tally.
- 27 Nov 2026 (5) — DATA-LOSS BUG FIXED: Firestore `set(..,{merge:true})` replaces a map with an empty `{}`. bkTallyApply always sent `{L:Lp}`; on a sync with item changes but no new ledgers, Lp was `{}` and the book's whole ledger map was wiped (happened to MH today: 93 ledgers gone, next sync recreated 126 under new ids). Now bkMerge drops empty maps (`bkNoEmpty`) and apply sends L only when non-empty. MH repaired: old ledger ids mapped to names from Tally line amounts (positional for equal CGST/SGST pairs), every one of 306 vouchers verified against Tally before rewriting ln/party/item-ledger ids.
- Full entry-level reconciliation tool (run in browser, not in app): Tally raw → per-voucher {ledger: amount, item: qty}; HR 1,311/1,311 vouchers, all lines, items, openings = Tally. Parser verified voucher-by-voucher against an independent extractor (note: TallyPrime here puts the sales ledger in ALLLEDGERENTRIES and again in ACCOUNTINGALLOCATIONS — add allocations only if the voucher is not already balanced).
- 27 Nov 2026 (6): every Tally pull now verifies itself (`o.check`): each voucher's signature (date, no., ledger-name→amount, item→qty, bill-wise) from Tally vs ours (`bkTlSig`/`bkOurSig`); any difference → the voucher is rewritten from Tally. Ledger and item openings follow Tally. Tally-sourced vouchers no longer in Tally are deleted here, only if the fetch parsed cleanly (`X.full`) and they are ≤ max(10, 5%) — otherwise held and reported. Result stored at `bk_books.tl.chk` and shown in the sync message ("✔ Checked against Tally: N entries — all match / x corrected").
- 27 Nov 2026 (7): ledger/item names are stored cut at 80 letters but Tally names were matched in full → a ledger with a longer name ("Interasia Lines Singapore … through agent …") was added again on every sync (14 copies in HR; 13 removed live, no vouchers used them). All name matching in bkTallyApply and the check signatures now goes through `bkNK` (trim, lower, first 80). Live auto-check run: HR 1,311 and MH 440 entries — all match, 0 corrected.
- 27 Nov 2026 (8): (a) Periods across financial years — From/To are free dates; `bkSetSpan` loads every FY between (`bk.fyTo`, Firestore `fy in [...]`), opening = first year's opening + all entries before From; quick picks "Last 12 months / Previous FY / Previous + this FY"; choosing a FY in the dropdown resets the span. Vouchers are saved into the doc of their own date's FY (`bkDocFor` + `fy` from the date); the "date must be in this FY" stop is gone. (b) Batch on bills like Tally's Batch Allocation (`bk30`): items that have batches show 🏷 Batch — sales/debit note pick from batches in stock as on the bill date (qty left, cost, godown), purchase/credit note type or pick a batch name; saved on the item line (`gst.items[].b/g`) and as `v.bat`; pushed to Tally as BATCHALLOCATIONS.LIST; picking more than a batch has left shows a warning. Tested on demo (span ledger + TB, batch pick/save/XML).
- 27 Nov 2026 (9): Batch Vouchers like Tally (`bk31`): item screen has a "All batches / 🏷 <batch>" dropdown (monthly and batch-wise views); clicking a batch row (item batch-wise or Stock Summary batch-wise) opens that batch's record — opening, every entry in/out (date, party, type, no., qty, rate) with running balance, cost and value left; Esc goes back; rows open the voucher. Uses `bk.itmM="B:<batch>"` so the existing back-stack works.
- 27 Nov 2026 (10): FIX — a period starting before the books' first year (e.g. 1-Jan-26 when books start FY 2026-27) opened FY 2025-26 and showed zeros; the start year is now clamped to `fy0` (opening of the first year is the true opening), the all-states loader also loads every year in the span, and choosing a year before the books start shows "no data for FY … — open FY …". MIS From/To months follow the span. MIS (`bk32`): right-side "📑 Choose reports" panel (hidden sections remembered per device; also left out of print/PDF/Excel); every chart shows all figures of a month under the cursor/tap (`rect.chHv` + #chTip); April trend falls back to `bk_books.misHist` (earlier months not in the books, e.g. Jan–Mar 2026 from the company's own MIS; `_scope:"all"` = used only in the all-states view), editable via "✏ Earlier months' figures".
- 27 Nov 2026 (11): MIS follows the Period bar (From–To dates) — its own Month/From/To boxes are gone (`bk33`); months = Period clamped to the books' first month and the last month with entries, with a line saying so ("the books start on 1-Apr-26 — no entries before that").
- 27 Nov 2026 (12) — WHOLE-COMPANY TALLY SYNC: Tally ignores SVFROMDATE/SVTODATE unless they carry TYPE="Date" — it silently returned only the current year, so the old sync never saw earlier years (HR has FY 2021-22 → 2026-27 = 6,909 vouchers; MH FY 2025-26 → 2026-27). New `tlPull` (bk34): company BOOKSFROM (`tlFirstYear`) → for every FY up to today: masters with that FY's period (ledger/item OPENINGBALANCE in a period = Tally's opening for that FY, verified: HR IGST Output [amt] (2021) / 3.15 Cr (2025) / 3.58 Cr (2026); branch ledger 0 → −4.03 Cr) + that FY's vouchers; applied per year via `tlApplyYear` (loads that FY's vm docs, takeOp+check). `book.fy0` set to the first year. In-memory book follows each patch so later years don't duplicate ledgers.
- 27 Nov 2026 (13): ran the whole-company import live (relay, same tlApplyYear code): HR FY 2021-22 712, 2022-23 843, 2023-24 1,046, 2024-25 1,360, 2025-26 1,558 (+2026-27 1,311); MH FY 2025-26 218 (+440). `fy0` HR 2021, MH 2025. Carry-forward check: every balance-sheet ledger's opening(y) + entries(y) = Tally opening(y+1) — HR 397/397, MH 33/33; only "Profit & Loss A/c" differs (Tally adds the year's profit), as expected. First year is read from the company's BOOKSFROM — no fixed year (cap 40 years).
- 27 Nov 2026 (14): MIS management pack (`bk35`, from SME MIS / CFO-dashboard practice): 0. Executive Summary — 12 KPI cards (net sales, volume, ₹/kg, GM%, PBT, receivables, DSO, inventory, DIO, payables, DPO, cash cycle) each vs last month and same month last year (green/red by direction), red flags (90+ dues >20%, one customer >15% of dues, GM 3 pp below 3-month avg, DSO +10 days, 3 loss months, negative stock), sales bridge (volume vs price effect), YTD vs last YTD; 11. Working capital & debtor ageing (DSO = dues / last-3-month debtor debits × days; DIO on COGS; DPO on creditor bills; FIFO ageing 0–30/31–60/61–90/91–180/180+, oldest dues top 10); 12. Customer concentration (top 15, share, cumulative, Pareto chart, top 3/5/10 and 80% count). Last year's months are loaded automatically for the comparisons (`bkMisNeedLY` → `bkSetSpan(f,t,lf)`).
- 27 Nov 2026 (15): MIS "🤖 What happened — system comment" box in every section (`bk36`, rule-based from the books: change vs last month / last year, volume vs price effect, customers that moved most, top items, returns / branch, PBT bridge GP vs expenses vs other income, expense heads that moved, billing vs collection and DSO, 90+ dues and largest, cash cycle, purchase cost/kg, slow stock (no sale 3 months), GST cash %, new / lost customers, freight ₹/kg); "➕ Add to comments" copies it into the section's comment (saved as before); also goes into Excel / PDF. Accounts screens use the full monitor width (≥1200 px; key bar space kept) and MIS charts sit two per row on ≥1500 px.
- 27 Nov 2026 (16): Freight ↔ bill linking (`bk37`, `bk38`): `bkFrLink` reads the narration + Tally ledger-line descriptions (`v.lnar`, now imported) + 🚚 bill no.(s) + text of an attached PDF: full bill numbers, "SO 074", "sales order no 085/084", lists, "079 to 081" / "AC/…/079 to AC/…/081" ranges, "MH051" (MH series), vehicle no. / buyer PO no. from the bill (Tally BASICSHIPPEDBY, BASICSHIPDOCUMENTNO, BASICFINALDESTINATION, VEHICLENUMBER, BASICPURCHASEORDERNO now imported into gst.x), else party name in the narration + nearest bill within 35 days. One entry for several bills is split by bill kg (else value). `bkFrRecs` rewritten (records carry `how`, `split`). Freight report shows % linked by method and the unlinked entries. 🚚 box: "📎 Attach transporter bill / LR" — stored with assets (Firestore parts, ≤4.5 MB), PDF text read with pdf.js (`fsPdfLines`) → fills bill no., kg; shows vehicle / LR found; scans/photos have no text. Existing bills get gst.x / lnar on the next sync (check rule).
- 27 Nov 2026 (17): FIX — MIS loads last year behind the scenes for comparisons, which made the FY dropdown jump to FY 2025-26 and snap back when changed. The dropdown now shows the Period's year (`bkFyShown`, `bk._fyShow`); changing it resets the comparison load key. FY list goes back to the books' first year.
- 27 Nov 2026 (18): speed (`bk39`) — freight bill index no longer calls bkV() per freight voucher (was ~740 ms for 80 entries); bkFrRecs, the whole MIS HTML, MIS auto-comment data, customer sales and ageing are memoised on (bk.vm, bk.book, period, language) and recomputed only when data changes.
- 27 Nov 2026 (19): (a) all-states view opens instantly from the session cache and refreshes behind (`bk40`). (b) Charts redrawn per the dataviz method (`bk41`, new `bkChart`): validated 8-hue palette (#257de0 #f47230 #00b894 #f2a600 #ee7fac #008a17 #6a4ce2 #ec4647; negative = critical #dc3c3d), no dual axis — right-axis series get their own panel below sharing the x-axis, 4px rounded data-end bars with 2px gaps, 2px lines with ringed 4px markers, nice round ticks, legend for ≥2 series, direct label on the last point (≤3 lines), hover band per month; Excel images keep the chart's aspect. (c) MIS "13. Explore" (`bk42`): by month / quarter / half / FY / customer / item / stock group / state / transporter × sales ₹[amt]kg, ₹/kg, bills, GP ₹ & GP % (avg cost), freight ₹ & ₹/kg (linked freight), compare previous period / last year, bars / line / table; top 20 + Other, share and cumulative %.
- 27 Nov 2026 (20) — finance handover (Oct-26 close) phase 1 (`bk43`): books year setting `ys` (ABC Jan–Dec; YTD in MIS uses `bkYtdStart`; quick picks This year / YTD / Previous year); 📋 Monthly close tab (9-step routine, statutory dates TDS 7 / GSTR-1 11 / 2B 14 / 3B 20 / PT with overdue colour, tie-outs: each bank vs statement input, stock ₹ & kg vs Tally stock summary input, debtors vs sales statement input, sales register vs sales ledgers, branch HR↔MH nets to nil, TB opening difference; open issues list with the 9 Oct items one click) — stored on the home book (`close[YYYY-MM]`, `issues`); 💹 Pricing & break-even tab (overhead/kg incl. freight with freight split, per item cost / break-even / target = cost×1.05 + overhead / last sale price / market price input / NRV write-down (AS-2) / hit incl. overhead / credit cost per day at interest %), agent commission ₹/kg per customer → monthly provision vs commission booked in Tally (`price.mkt`, `price.comm`, `price.int`); MIS sections get a ✅ Solution box next to the comment (saved as `<sec>_sol`, exported).
- Phase 2 pending: Fixed Asset Register; Schedule III BS/P&L + AS-3 cash flow + ratios/forex/cash forecast/statutory/risk + external workbook; GST HR/MH/All, TDS by section, customs BOE-wise.
- 27 Nov 2026 (21): refresh keeps the screen (`bk44` + shim): UI state (book, FY, span, period, tab, ledger, item, explore, scroll) saved in localStorage `bkUiState`, last screen HTML in sessionStorage `bkUiSnap`; after a reload the same screen opens and the last screen shows dimmed with "fresh figures on the way" until data arrives. Build stamps `<meta name="mc-build">` (sha1 of the page); "🔄 अपडेट" compares it with the server copy — same version → `__appSoftRefresh()` (re-open listeners, clear caches, keep screen and position, no reload); new version → save state and reload.
- 27 Nov 2026 (22): charts v3 (`bk45`): every chart in its own card (14px radius, soft shadow, padding, 18–24px around), consecutive charts grouped into a grid (`bkChartRow`, minmax 540px, 22px gap — two per row on laptops, one on narrow screens, cards top-aligned); larger type in the SVG (title 17, axis 13.5), taller plots, dotted light grid with a solid zero line, smooth lines with a soft area under single lines, bars at 82% opacity with the latest month solid and its label bold, value labels only on highest / lowest / latest bar, end labels on lines pushed apart so they never overlap.

(23) 27 Nov 2026 — Fixed Asset Register tab (bk46, "far"): assets on bk_books/{pid}.far.assets; seeded from Fixed Assets ledgers (openings with acc-dep allocated by cost, each debit = an asset); SLM Schedule II lives, 5% residual, full month from put-to-use; category summary, month-wise, depreciation JV + catch-up JV vs Tally booked; recon cost / acc dep / NBV / depreciation; disposals with loss/gain; IT WDV blocks (half rate < 180 days), opening WDV stored per FY in far.itwdv.

(24) 29 Nov 2026 — GST workspace (bk47, tab "gst", now a Period tab; also shown in the all-states view): GSTR-1 tables 4/5/6A/7/8/9B/12 (B2B/B2C)/13 + offline-tool JSON + Excel; GSTR-3B 3.1 a–e, 3.2, 4A–4C, 5, 6.1 with Rule 88A set-off, RCM cash only, interest / late fee; GSTR-2B/IMS recon (upload JSON/Excel, stored in bk_vm doc {pid}_g2b_{YYYY-MM}); law checks; HR/MH/All; GST ledger roles (auto by name, override in home book gst.map). Tax read from GST ledger lines per voucher; set-off / payment journals skipped.

(25) 29 Nov 2026 — Compliance GST forms by law: new GST registration types tds (GSTR-7, 10th), eco (GSTR-8, 10th + GSTR-9B 31 Dec), isd (GSTR-6, 13th), nrtp (GSTR-5, 13th), oidar (GSTR-5A, 20th); LUT RFD-11 due 31 Mar when the business has the "export" activity (ITC-04 already came from "jobwork"). Applicability counts only regular GSTINs as regular.

(26) 29 Nov 2026 — TDS/IT/ROC by current law: client flags tdsNri (Form 144, old 27Q) and tcs (Form 143, old 27EQ; from tax year 2026-27 due 31 Jul/Oct/Jan/May like TDS); certificates Form 130/131/133 from FY 2026-27; ITR due: TP 30 Nov, audit 31 Oct, from 2026 non-audit business 31 Aug, others 31 Jul; DIR-3 KYC once in 3 years from 2028 (30 Jun); OPC AOC-4 27 Sep.
(27) Compliance ⇄ Accounts link (bk49): Accounts GST page writes bk_books/{pid}.gstSum[YYYY-MM] (sales tax, liability, ITC, cash, RCM, errors). Compliance task detail for GSTR-1/3B/PMT-06/IFF shows those figures (quarter = 3 months) + "Open in Accounts" (jumps to that book, month, GST tab). Accounts GST page lists that GSTIN-month's compliance tasks (status, due, filed, ARN) and opens them.

(28) 29 Nov 2026 — TDS / income tax tab (bk50, "tds"): deductions = credits to TDS ledgers with a party (section from ledger name, override home book tds.map); deposits = TDS ledger debits against bank, FIFO to months; due 7th (Mar → 30 Apr); interest 1.5%/month; missed TDS by thresholds (194C 30k/1L, 194J 50k, 194I 50k/month, 194H 20k, 194A 10k, 194Q 50L) from expense ledger names; rate check (PAN 4th letter, no PAN 20%); Form 140/138/144/143 quarter working; advance tax estimate (rate in tds.itRate, default 25.168%). Writes tdsSum[YYYY-MM]; compliance TDS-*/TCS-* task detail shows it with "Open in Accounts" (bkLinkJump now takes a tab).

(29) 29 Nov 2026 — External statements tab (bk51, "ext"): Schedule III Div I BS (31 March = Tally opening of next FY; GST input/output netted; P&L A/c to surplus) and P&L (heads by ledger name; all-states view eliminates HR↔MH branch sales/purchases), AS-3 indirect cash flow month + YTD with tie-out (cash = cash + bank + OD), Schedule III ratios with >25% reasons (home book ext.rk), FIFO ageing debtors/creditors + forex, 3-month cash forecast (overrides ext.fc), statutory tracker from compliance items, risk register (auto + ext.risks), Excel workbook. Verified live on HR and all-states Oct-26: BS difference ₹−480.62 (= Tally opening difference), cash flow tie-out 0 for month and YTD.
(30) Customs BOE-wise (bk52): GST page sub-tab "Customs (BOE)" from customs/IGST-on-import ledgers, BOE no from narration, matched with 2B IMPG.

(31) 29 Nov 2026 — MSME tab (bk53, "msme"): supplier tags in home book msme.map[name]={t:mi|sm|me|tr|no,u:Udyam,d:agreed days ≤45}; FIFO bill-wise due dates (MSMED s.15), s.16 interest at msme.rate (default 17.25% = 3 × RBI bank rate 5.75%, Oct-2026) compounded monthly; 43B(h) disallowance at 31 March (micro/small, not traders, not medium); MSME-1 half-year working (dues over 45 days), snapshot msmeSum shown on compliance MSME-1 tasks; Schedule III BS line "of which micro and small" under trade payables.

(32) 29 Nov 2026 — GSTR-9 / 9C working (bk54) as a GST sub-tab for a full-FY Period: Tables 4, 5, 6B (inputs / capital goods / input services from the purchase side ledgers), 6C/6D, 6E, 7, 7J, 8A from the 12 stored 2B docs, 9, 17 HSN; 9C turnover per books vs GSTR-9. Rule 47A self-invoice check for RCM from unregistered suppliers. FEMA: foreign creditors over 180 days flagged in Statements → Ageing + forex.

(34) 29 Nov 2026 — Commission bills reworked (agent's invoice format: agent name/address/PAN on top, "Bill to" company, invoice no <initials>/yy-yy/NNN, period, SAC 996111, total, amount in words, non-registration declaration, agent signature; no voucher numbers, no TDS, nothing saying we prepared it). PAN box in the list saves to the ledger (L.pan); bills blocked without PAN. Ledger screen of an agent shows "🖨 Commission bill" per month + Print all (bk56). PAN also comes with the next Tally sync (INCOMETAXNUMBER).

(35) 29 Nov 2026 — Tally sync now takes every ledger detail: one "List of Accounts" (Ledgers) export per pull (tlLedDet → bk._tlDet) parsed by bkLedDetails: PAN, pincode, country, phone, mobile, email, contact, credit period, GST registration type, MSME type + Udyam no, bank (IFSC, account no, bank name), TDS deductee type. New ledgers get them; existing ledgers are patched whenever a detail differs (BK_LDET). Openings still come from the period collection.

(36) 29 Nov 2026 — Master changes follow Tally on every sync (manual and the 3-minute auto sync): new ledgers / items are added; existing ledgers get changed GSTIN, state, address and every BK_LDET detail; ledgers parked in Suspense (seen in a voucher before their master) move to their Tally group; items get changed HSN / GST rate. The full ledger-master export runs only when Tally's ledger count or last ALTERID changes.

(37) 29 Nov 2026 — Speed (bk57): bkV, bkReport, bkStock, bkGstRoles, bkTdsLeds, bkFrSet cached on a data fingerprint (bkFp: each month doc's voucher count + latest `at`, book object, ledger/item counts, period). Re-draws that do not change data reuse the work; any data change gives a new fingerprint.

## (38) 29-Nov-2026 — Tally-like fixes from user screenshots
- Language: default is now English everywhere (key `cr_lang2`); the top bar (shim) follows the same choice. Hindi only when picked.
- Voucher entry (bk58): next number continues the Tally series (AC/2026-27/102 → 103); item line takes the ledger last used for that item;
  GST / round-off post to the company's own Tally ledgers (rate-aware); unused starter ledgers ("Sales", "Output CGST"…) hidden in Tally books;
  stock and batches counted as on the bill date in that bill's FY (bkStock default no longer adds earlier years).
- Ledger (bk59): Tally columns (Date · Particulars To/By · Vch Type · Vch No. · Debit · Credit · Balance), Opening / Current Total / Closing, Alt+F1 detailed.
- Party ledgers: "Business with this customer / supplier" (kg, ₹/kg, GP/kg, freight/kg, cost of credit, net earning, share, order gap, rate trend, items vs others).
- Expense / income ledgers: behaviour card (monthly, % of sales, fixed/variable, effect on profit, payees, law notes: TDS / ITC / IT / Schedule III).
- Dashboard: "Business at a glance" (margins, growth, debtor/creditor/stock days, cash cycle, break-even, top customers/items/expenses, watch-outs).
- Schedule III BS / P&L lines open into their ledgers (▸/▾ + "Show all ledgers"). Compliance task lists removed from Accounts TDS / GST pages.
- (38b) TDS certificates: bkCertParse (Form 131 / 16A text, footer "PAN of Deductee"), bkCertMatch (PAN, else name), L[id].tdsc map, bar on party ledger,
  bkCertScan on book open (Compliance F16A proofs), "⬆ Upload TDS certificates" (TDS page + ledger) re-links missing artifact-era proofs. Shim: __blobPutId.
- (38c) bk62: certificate matching across all GSTIN books of the PAN (bkCertBooks via bkConsMembers): panMap (confirmed PAN → ledger) → ledger PAN / GSTIN-PAN →
  else candidates (same TDS in that quarter, name / contact words) shown in a pick sheet; unsure ones wait in book.certQ (banner on TDS page + dashboard).
- (38d) Practical test on live HR book: sales bill saved (AC/2026-27/113, CGST/SGST Tally ledgers, batch 260813, stock 5→0, print OK) and deleted;
  purchase (a supplier) saved with "Purchase @ 18%" + IGST Input and deleted. Fixes: bkDefLed knows branch / import / domestic parties and GST-rate
  ledgers; purchase No. mirrors the supplier's bill no. when the books number purchases that way; Alt+F1 on ledger; dashboard supplier count;
  "Can't reach the data" banner only after a real server check.
- (38e) Period across FYs checked live (1-Oct-25 → 30-Sep-26): fixed bk57 bkV cache ignoring bk.cut (P&L / stock were zero for any Period not starting
  1 April), TB adds Opening Stock + opening difference (Tally style, now balances), dashboard uses the Period's P&L (bkPerPL) with closing B/S figures.
  All 510 B/S ledgers computed across years equal Tally's FY25 and FY26 openings. Book "ys" is Jan–Dec on ABC (FAR / YTD use it) — user's setting.
- (38f) One Period bar everywhere in Accounts: no "As on" mode (TB / BS / dashboard show From → To with a note that balances are at the To date),
  voucher registers + masters added to BK_PER_TABS (old FY month drop-down #bkRp removed), FY drop-down #bkFy hidden (bkSetSpan still sets it).
- (38g) Compared with TallyPrime (EDU, ABC Group Co, AC/2026-27/104): invoice print now shows company address + UDYAM (bill details form has
  UDYAM), batch under each item, tax lines with the voucher's own GST ledger names; Tally import reads payment terms, reference, consignee
  (ship-to), IRN / Ack / e-Way bill when present (tags best-effort, not yet verified against an XML export — EDU export failed). Voucher form
  shows current balance of party and item ledger. Pending (next session): e-invoice QR on print, voucher types (GST Invoice etc.), full Tally
  print-config list, other voucher types' print.
- (39) 02-Dec-2026 Date typing: every <input type=date> (both parts) gets a Tally-style text box (bkDateText via MutationObserver; native input
  kept hidden with the ISO value, its .value setter mirrors into the text). Accepts 1-4-25, 01/04/2025, 1.4 (year from FY), 010425, 01042025,
  "5 apr 26", "15"; Enter / Tab / blur commits and fires input+change; 📅 opens showPicker(). Period bar: From→Tab→To no longer redraws midway;
  Enter / Apply / leaving applies both. Tested headless (Playwright, local mode).
- (40) 04-Dec-2026 Stock item screen: item picker (type-to-search datalist + ◀ ▶ previous / next, n / total), filter "Inwards only /
  Outwards only" (bk.itmF; hides the other side's columns, and in the voucher list the other side's rows), monthly rows only for the Period's
  months with the opening carried to the Period start (was showing every month from FY start). Tested headless with sample data.
- (40b) Stock Summary gets the same tools: "Find item" (rows narrow while typing, Enter opens the first, Esc clears) and the shared
  Inwards only / Outwards only switch (bk.itmF, same as the item screen). Item screen now reads SK.mv (bkStock movements carry v / val / inv),
  so it shows exactly what the Summary counted (PBC-003 showed 17 kg in the Summary but 0 on the item screen).
- (40c) Stock Summary Inwards only / Outwards only is now its own view (bkStkIO), not a hidden column: qty + value at item AND stock-group
  level (kg totals), avg rate, purchase-bill part / main supplier (in); outwards at cost, sales value from bills, avg sale rate, gross profit
  and GP %, main customer (out); only items that moved that way; grouped like the summary, search narrows rows (expands collapsed groups).
  Normal view's group rows now show kg as well as ₹ for opening / inwards / outwards.
- (41) 09-Dec-2026 Dashboard drill-down: each "Business at a glance" warning has "See records ›" (bkBizDetail: slow stock with last sale /
  days idle, customers who stopped with usual gap / last bill / due now, month-wise gross margin + lowest-margin items of the month,
  negative stock, sales by customer with cumulative share, working capital → Outstanding). Tiles open their report (P&L, Outstanding,
  Stock, Ratios, Pricing) or the matching record. Rows open the ledger / item. Data kept in bk._biz at render.
- (42) 09-Dec-2026 "➕ New entry" strip (#bkQE) on the dashboard and every report screen (not in the all-states view, not for view-only):
  all voucher types with their keys, plus context entries — party ledger: Sale/Receipt/Credit note (customer) or Purchase/Payment/Debit note
  (supplier) with the party filled; bank/cash: Payment/Receipt/Contra with that account; expense: Payment/Journal; item: Sell/Buy (item
  filled) + Stock journal (bkQuick fills #bvParty / first .biIt / .blL rows). Dashboard figures, warnings and links take Tab focus and
  open with Enter (window capture listener on data-kb).
- (42b) Slow stock: last sold / used and last came in from ALL loaded books (any year); slow = no movement in or out for 90 days (new stock
  is not "slow"); detail shows Last sold / used, Last came in, Lying for (days + band 3–6 m / 6–12 m / 1 yr+); header "as on <date> · n items · ₹".
- (43) 09-Dec-2026 Dashboard record sheets: wide (#sheet.bkWide, cleared by openSheet wrapper), compact rows, Total row in every list,
  ⬇ Excel (ExcelJS, CSV fallback) and 🖨 Print / PDF of what is shown (bkSheetXl / bkSheetPrint). Gross-margin record is now Tally's
  monthly trading account: sales, opening stock, purchases, direct exp., closing stock (bkStockAt at month end, FY opening on 1 Apr), cost
  of sales, GP, GP %, and "Why different" (pts vs average; negative direct expenses with the credit vouchers; bought far more than sold;
  stock fell; items sold below cost; month not complete). Tap a month → that month's P&L.
- (44) 09-Dec-2026 GP = Tally: Tally Sync (tlStockMonths, current + previous FY) fetches the closing stock value Tally shows at every month
  end and at 31 March (Collection StockItem CLOSINGVALUE with SVFROM = 1 Apr, SVTO = month end; sign handled), stored as book.tcs
  {"YYYY-MM-DD": value}; the all-states view sums members' tcs (only dates every member has). bkReport (R and R.before), bkStockAt,
  bkXStock use it when the date matches, so P&L, GP, balance sheet, dashboard and the month-wise GP table equal Tally's figures; ✔ / ≈ mark
  Tally value vs our average-cost working. Not tested against a live Tally (bridge not reachable); logic tested headless.
- (45) 09-Dec-2026 bk63 Tally parity pack:
  - Alt+C / "Month-wise columns" button on P&L and Balance Sheet (also the all-states view): one column per month of the period
    (P&L via bkPerPL(bkRepFor(f,t)), BS = position at each month end) + Total; group rows expand to ledgers via the existing
    ▸/▾ + Detailed (Alt+F1) mechanism; ⬇ Excel (bkTblXl). Cached in bk._colC on bkFp.
  - Item-wise Tally closing stock: tlStockMonths also fetches CLOSINGBALANCE; book.tcsI[y]={n:[names],d:{date:[[idx,q,v]]}};
    bkSkTally patches R.SK / R.before.SK / bkStockAt (Stock Summary, profit, godown use Tally's qty & value); cons sums by name (bkTcsIPack).
  - Voucher type names: sync stores rec.vt; form shows #bvVT (most used first) and numbers per type (bkSeriesVT); saved as rec.vt;
    Tally export uses v.vt; Day Book / registers / ledger show it.
  - Header "Sales / Purchase ledger (all lines)" #bvHL sets every item line (and new lines).
  - e-Invoice QR in invoice print (qrcode-generator 1.4.4 from cdnjs, x.qr kept up to 4000 chars); Payment / Receipt / Contra print in Tally
    layout (Account / bill refs / Through / On Account of / words / signatures); other vouchers use the voucher-type name as title.
  - Ledger condensed: "(as per details)" when several opposite ledgers. Stock Summary: 🏬 Godown-wise switch (from batch allocations).
  - Sales register: 💹 Show Profit (Ctrl+F7) — bill-wise GP at average cost.
  - Bill-wise outstanding already uses Tally refs (bkPartyBills, v.bw) — no change.
  Tested headless with sample data (t/p63.js, t/qr.js). Not tested against live Tally (needs a Tally Sync for vt / tcsI / QR).
- (46) 09-Dec-2026 bk64 Tally Auto-Sync agent (user: "bridge nhi chalta", wants sync to run by itself). The site opened as
  `?sync=1` = agent: shim keeps LOCAL persistence, no idle / rapid-reload log-out; app draws only a log, tlPost goes straight to
  http://127.0.0.1:9000 (needs Edge started with --disable-web-security + its own --user-data-dir; falls back to bridge / .bat),
  every 3 min lists bk_books with tl.co, opens each (current FY) and runs tlSync with dir forced to "pull" (never writes to Tally),
  writes bk_books/<pid>.tlAgent {at,ok,msg,via}; the normal Tally box shows "🤖 Auto-Sync last run …".
  Set-up on the Tally PC: Startup-folder shortcut →
  msedge.exe --headless=new --disable-web-security --user-data-dir=C:\MCS --disable-features=LocalNetworkAccessChecks,BlockInsecurePrivateNetworkRequests https://mukeshcompliances.github.io/?sync=1
  First run once without --headless so the user logs in himself. Plumbing tested headless (t/ag.js); not yet run on the user's PC.
- (47) 09-Dec-2026 "N entries not found in Tally — please check" had no way to check. Check-sync now stores them per FY in
  bk_books.tl.held[fy] = [{id,doc,d,t,vt,no,p,a}] (≤400); Tally box shows "⚠ N entries not in Tally — view / remove" → sheet (year,
  date, type, no, party, amount, total, Excel) with a two-press "Remove all here" (soft delete del:true). Filled on the next sync.
- (48) 09-Dec-2026 Offline checking by Claude: Tally sync (tlStockMonths → tlLedMonths) also stores Tally's own ledger closing balances
  at every month end (Collection Ledger NAME,PARENT,CLOSINGBALANCE, SVFROM 1 Apr, SVTO month end; Dr = +) as book.tlb[y]={n,d}.
  Tally box got "⬇ Data file for checking (send to Claude)" (bkDataFile: book + all vm, gzip). With that file Claude rebuilds every
  report headless and compares with Tally's figures (tlb / tcs / tcsI) without the user's PC.
- (49) 09-Dec-2026 Checked on the user's real data files (HR 06…, MH 27…; kept only in /home/claude/data, never committed).
  ROOT CAUSE of "sab galat": Tally's month-end stock (book.tcs) is wrong for 30-day months / Feb — Tally ignored SVTODATE and sent
  today's stock (HR ₹[amt], MH ₹[amt]on Apr/Jun/Sep/Nov/Feb ends, both years), so (44)'s override made month GP swing
  (e.g. HR Apr-26 GP −₹[amt]). 31-day months matched our own valuation within ~₹[amt]. Fix: bkTcsClean ignores a value repeated on
  3+ dates and dates after today (also in the cons sum); bkTcsI only where the total is trusted; Tally collections now use a unique
  name per date (MCStkV<date>, MCLedB<date>) in case Tally reuses a cached collection. Also: Tally's "Profit & Loss A/c" ledger
  (accumulated profit, ₹[amt] Cr on HR) came under Suspense → shown under Reserves & Surplus (bkL wrapper).
  The files had no tlb / tcsI (made before the new sync) — ledger-wise check against Tally still to do with a fresh file.
- (50) 09-Dec-2026 USER RULE: "har chiz voucher-wise sync ho, calculation vouchers se" — no date-wise figures from Tally.
  bkTcs / bkTcsI now always null (so (44)/(45) stock overrides are off), tlStockMonths / tlLedMonths are no-ops (sync is vouchers +
  masters only). Stock, GP, P&L, BS = vouchers at average cost (same as before (44)). Do NOT bring back Tally month-end figures.
- (51) 09-Dec-2026 Renames in Tally are understood (user: "system ko samajhna chahiye ki naam change hua h"). Sync fetches GUID of
  ledgers and stock items; L[id].gu / I[id].gu (≤6) + aka (old names). bkTallyApply matches by GUID first, then name / old names; a
  GUID match with a new name renames in place (same id, history kept, old name in aka). On a check sync, a src:"tally" ledger / item
  not in Tally's list any more gets op[fy]=0 + tlGone (was the MH ₹[amt] opening difference: renamed GST ledgers kept their old
  openings); bkL hides tlGone ledgers with no opening and no entries. Vouchers move to the new name by themselves (bkTlSig uses names).
  Fixed: opening patch used to overwrite other ledger fields in Lp (now merged). Unit-tested (t/ren.js); needs one sync on real data.
- (52) 09-Dec-2026 No more manual sync: a linked book syncs from Tally 3 s after it opens and every 3 min even with the tab in the
  background (was: only while the tab was visible, first run after 3 min). Automatic is ON by default once a company is linked
  (tlAutoOn: auto!==false); default-automatic runs are pull-only (dir forced to pull for that run; "both" only if the user ticked
  automatic himself). Cross-tab lock __tl_lock_<pid> (4 min) so two open tabs never import at once. Tested t/auto.js.
  Still per open book on this computer; all companies without the site open = the ?sync=1 agent (46), not yet installed.
- (53) 09-Dec-2026 The all-states view (read-only) now syncs every member's linked Tally company by itself: 3 s after it opens and
  every 3 min (tlConsSync): member book swapped in with renderBk suppressed (bk._noRender), tlSync (pull by default, per-member lock),
  state restored, view reloaded (cons cache cleared) + toast per state. User's screenshot was the all-states view, where nothing synced.
- (54) 09-Dec-2026 User: all-states dashboard showed 1 watch-out, "pehle 3". Checked with the real files: old code (before bk63) and
  new code give the same (combined figures: largest customer 20.8% < 25%, debtor days < creditor days → only slow stock); 3 were in
  the Haryana book. Added "Each state on its own" block in the all-states dashboard: bkBizHtml wrapper runs each member book
  (window.__consRaw stashed by the active bkConsLoad; cons renders through consRO) with the same period transform and lists that
  state's watch-outs (HR: customer A 61.5%, slow ₹[amt], 187 vs 115 days; MH: customer B 28.9%, slow ₹[amt]). Tested t/warnc.js.
- (55) 09-Dec-2026 Compared with the user's Tally group-company P&L Nov-26 (ABC Group Co): sales, purchases, direct / indirect
  expenses, indirect income match to the paisa; only stock differed (ours opening [amt] / closing [amt] vs Tally
  [amt] / [amt]). Cause: the all-states view valued merged items together (branch transfer prices mixed into the
  average). Fix: cons bkReport wrapper values stock per state (member book swapped in, cached bk._consSk) and adds up (bkSkSum for
  R.SK / before.SK). Now opening [amt] (Tally −5,207.12), closing [amt] (Tally +46,400.69), GP [amt]
  (Tally [amt]). Rest = item average cost; needs Tally's item-wise Stock Summary to find.
- (56) 09-Dec-2026 Remaining stock gap (₹[amt]–₹[amt] per date, HR Oct-26 −1.7k, MH Oct-26 +6.9k, HR Mar-26 +34.8k): our batch-wise
  valuation (bk28 bkBatchClose) had to GUESS which batch the opening stock sits in. Sync now brings the item master's opening batch
  allocations (StockItem BATCHALLOCATIONS.LIST: batch, godown, opening qty/value) into I[id].ob[fy]; bkBatchCalc wrapper uses them and
  values each batch at (opening value + inward value)/(opening qty + inward qty). Unit-tested (t/ob.js); real effect needs one sync.
  Note: plain item average (no batches) would be ₹[amt] off on HR Oct-26 — batch-wise is what Tally does here.
- (57) 09-Dec-2026 USER DIRECTION: "accounting ke rules software ke base mein ho, sab apne-aap theek ho, mujhe batana / screen bhejna na
  pade; Tally jaisa dikhe". Do not report problem lists to him; fix by rule. Rules built in so far (bk "Accounting rules" block):
  Rule 1 — a Tally voucher (same tk/GUID) counts once (bkV keeps the latest copy).
  Rule 2 — continuous books (bkAutoCarry): a year with no opening of its own (or carried earlier: book.cf[y]) gets last year's closing:
  A/L ledgers carried, profit to the "Profit & Loss A/c" ledger (else Capital), P&L heads zero, items' closing qty/value → opening;
  recomputed each time the year opens so changes to last year flow through; skipped for years whose openings came from Tally sync.
  Earlier today, also rules: group company = sum of states' stock; renamed / removed Tally masters (GUID, stale openings);
  P&L A/c ledger under Reserves; batch-wise opening from item master; calculations only from vouchers + masters.
  Tested t/carry.js (dedupe + carry + re-carry after a change).
- (58) 09-Dec-2026 User: "saare niyam jodo, ek-ek karke, par ek doosre se gadbad na ho". Regression suite _dev/tests_rules.js (copy of
  /home/claude/t/rules.js; real-data part needs the user's data files, which stay outside the repo): unit test per rule + invariants
  on both states × FY25/26 (TB / BS differ only by the opening difference, Dr = Cr, months = year, stock = items, outstanding =
  ledgers) + all-states = sum of states. RUN IT AFTER EVERY CHANGE; all must pass before deploy. 58/58 now.
  Rule 6 (entry, like Tally): supplier bill no. once per party per year (stop), voucher no. once per type per year (stop), cash below
  zero on the date → warning in the summary. bkVForm records bk._editId so editing doesn't clash with itself.
- (59) 09-Dec-2026 Rules 7–9 (entry, all as warnings in the voucher summary, Tally-like), suite 72/72:
  R7 GST: party state from GSTIN first (fixes IGST vs CGST+SGST when the state field is wrong), foreign party (cty ≠ India, no GSTIN)
  = inter-state, non-GST rate warned (BK_GST_RATES), bad party GSTIN warned, GST on purchase from unregistered → "no ITC".
  R8 TDS: expense (194C/J/I/H/A by ledger name) to a supplier without a TDS line crossing the single-bill / yearly / monthly(194I)
  limit (BK_TDS) → "TDS 194x @r% ≈ ₹x due". R9 bill-wise: Agst Ref must be a pending bill of that party and not more than pending.
- (60) 10-Dec-2026 Filed GSTR-1 ↔ books (user: "system se hi karwani hai"): GST → GSTR-1 tab, block "Filed GSTR-1 ↔ books" with upload
  (portal JSON or ZIP via JSZip 3.10.1). bkR1fParse (b2b, b2cl, exp, cdnr, cdnur, b2cs, hsn) → bk_vm doc <pid>_r1f_<yyyy-mm> {r1f};
  bkR1fRecon matches invoice by table + number (case/space-insensitive): ok / differs (GSTIN, date, taxable, IGST/CGST/SGST > ₹[amt]) /
  in books not in R1 / in R1 not in books, plus table totals (B2B…B2CS, HSN). Note: bkTab renders GST through bkGstHtml — every
  bkGstPage wrapper must end with bkGstHtml=bkGstPage. Tested on HR Nov-26 (tampered portal JSON caught both changes); suite 73/73.
- (61) 10-Dec-2026 Compliance GSTR-1 / GSTR-3B proof check now also matches the return's sales (taxable, tax) with the books of the
  same GSTIN + month (bkBooksSalesOf: finds bk_books by gstin, loads that FY's vm, swaps state, bkGstDocs out, nil excluded, notes
  signed). On upload (checkFiles wrapper adds rows "Books (Accounts): ₹x" ✔/✖) and on opening an entry already filed (openDetail
  wrapper appends the rows to the shown table). HR Nov-26: books [amt] / [amt] = the filed GSTR-1. Suite 76/76.
- (62) 10-Dec-2026 User: GST check rows must open; "problem hai to R1 match kaise?". (a) Check rows → voucher (bkCkVid: doc no + date),
  ↗ marker, class bkV. (b) R1 = books ≠ right: filed-R1 panel and compliance proof rows add "books have N GST errors — they went into
  the return too" (bkBooksSalesOf also runs bkGstChecks). (c) Root cause of HR "Wrong tax head" (a sample-debtors ledger, POS 06 with
  IGST): Tally's PLACEOFSUPPLY was never synced; bkTlDisp now stores x.pos (PLACEOFSUPPLY → CONSIGNEESTATENAME → STATENAME via
  bkStCode), check-sync re-imports vouchers missing it, and bkGstDocs uses the invoice's POS first. Suite 81/81.
- (63) 10-Dec-2026 ROOT CAUSE "Tally se sab nahi aa raha": the voucher sync is a TDL Collection with an explicit FETCH list, so Tally
  sent only those fields — PLACEOFSUPPLY, consignee, IRN/QR, order ref, due date, supplier bill date… were never in the reply
  (bkTlDisp parsed tags that weren't there). Fix: tlVchFull — for this + last FY, every month whose max ALTERID changed is also
  exported as Tally's Day Book (TYPE Data, EXPLODEFLAG Yes = whole voucher objects) and replaces the short copies (by GUID) before
  parsing; months done are kept in book.tl.dbk[ym]=alterid (saved after tlApplyYear). First sync after this is slower (all months
  once). bkTlDisp also keeps refD, reg, rcm, pdc, pgin, buyer. Still from masters only partly: ledger opening bill-wise, cost
  centres, bank instrument on payments, ACTUALQTY vs BILLEDQTY, item costing method, godown/unit masters — next.
- (64) 10-Dec-2026 More from Tally, used: bank details per voucher (BANKALLOCATIONS → rec.bd, printed), cost centres
  (CATEGORYALLOCATIONS/COSTCENTREALLOCATIONS → rec.cc [{l,c,a}]), stock moves by ACTUALQTY (free qty), item COSTINGMETHOD (I.cm;
  FIFO / Last Purchase Cost valued by bkCmVal, average unchanged), ledger master opening bills (BILLALLOCATIONS → L.obm string) and
  continuous bill-wise opening (bkCarryBills: last year's pending bills → L.obw[y]); bkPartyBills uses them only when their total =
  the ledger opening (balance never changes, only ageing). Suite 95/95. USER: does not want pending lists — just keep doing.
- (65) 10-Dec-2026 Cost Centre Break-up report (tab "cc", 🎯, period-based, centre → ledgers Dr/Cr, Excel) from rec.cc.
  Tally keys: F2 → period From box, Esc → previous report (history in renderBk wrapper). Balance Sheet and P&L now open in Tally's
  horizontal T format by default (Liabilities | Assets with Tally primary groups; P&L Dr/Cr with Gross Profit c/o – b/f, Nett
  Profit); "↕ Vertical" / "⇆ Tally format" toggle (bk.tFmt), negatives as (-). Both sides equal on HR Nov-26. Suite 100/100.
- (66) 10-Dec-2026 Rule 19 inventory at entry: item out (sales, debit note, stock-journal consumption) above stock on the date →
  "Negative stock" warning; qty × rate ≠ amount (> ₹[amt]) → warning. Inventory rules now: valuation (average / batch-wise with Tally
  opening batches / FIFO / last purchase), actual qty moves stock, item openings carried yearly, all-states = sum of states,
  godown-wise, negative stock + qty×rate at entry. Suite 103/103.
- (67) 10-Dec-2026 Rule 20 voucher types (entry): Contra only cash/bank/OD (stop), Payment needs cash/bank Cr, Receipt cash/bank Dr
  (stop), cash/bank in Journal → warning, round off > ₹[amt] → warning. Suite 110/110.
- (68) 10-Dec-2026 User: sync too slow, "baar baar shuru se". Fixes: (1) past years (< this FY−1) unchanged in Tally are skipped — quick
  Voucher DATE,ALTERID collection → "count|maxAlterId" vs book.tl.ysig[y] (saved after apply); (2) Day Book full months capped at 3 per
  run, newest first — the rest follow in later runs (tl.dbk keeps finished months, so nothing restarts); (3) one sync at a time: lock
  __tl_lock_<pid> with 30 s heartbeat (90 s expiry), also tlState.busy; manual press while running → toast. Suite 113/113.
- (69) 10-Dec-2026 "Update karte hi sync band": the reload left the sync lock behind, so the same tab skipped syncing for up to 3 min.
  Lock now "time|tabId" (tab id in sessionStorage survives reloads); a lock from this same tab is ignored; a lock from another tab
  → retry after 95 s. A reload mid-sync no longer leaves the direction stuck on "pull" (__tl_dirbak_ restored on load). Suite 115/115.
- (70) 10-Dec-2026 Still "baar baar": every 3-min run re-read and re-applied this and last year in full. Now every year (current too)
  is skipped when Tally's vouchers (count|max ALTERID) + masters fingerprint (tlMastersSig: ledgers & stock items count.maxAlter,
  cached 60 s) equal book.tl.ysig[y] and, for this/last year, every month is already in tl.dbk. Status shows "checking FY…" while the
  quick look runs. An idle sync = a few small requests. Suite 117/117.
- (71) 10-Dec-2026 GST place of supply for an unregistered buyer without POS on the bill and IGST charged = delivery state named in
  dispatch / consignee / buyer / narration (s.10(1)(a) IGST Act; bkPosGuess → bkStateInText, own state ignored).
- (72) 10-Dec-2026 CONFIDENTIALITY: this repo is PUBLIC. Client names, GSTINs, customer names and figures were scrubbed from code,
  tests and this file (client → "ABC", fake GSTINs with valid checksums). NEVER write client / customer names, GSTINs, emails or
  amounts in this repo again (handover, tests, commit messages). Real data files stay outside the repo (tests read BOOK_A / BOOK_B).
  Older commits in git history still contain them until history is rewritten.
- (73) 10-Dec-2026 State book was linked to the Tally GROUP company (name contains "Group", lists both GSTINs, so tlCheck passed it as
  a multi-GSTIN company): openings of ledgers and items for the year became the group's (stock several times too high). Guards:
  tlCheck blocks any company named group / consolidated; tlApplyYear refuses a pull whose vouchers carry another GSTIN (> 5 %,
  unless the book is a real multi-GSTIN company). Year fingerprint now starts with the company name, so re-linking the state's own
  company brings every year again and Tally's correct openings overwrite the wrong ones. Suite 121/121.
- (74) 10-Dec-2026 A book still linked to a group company: sync stops before starting and the Tally box shows a red line "group company
  — Unlink, then link this state's own company". Automatic runs paint one steady line ("checking with Tally (automatic)") instead of
  every year flashing by (bk._tlAuto).
- (75) 10-Dec-2026 (a) Tally-linked books without the starter GST ledgers could not save GST bills ("GST / Round Off ledger missing"):
  starter-ledger check skipped when the book is Tally-linked (bkTaxLed maps to Tally's own GST ledgers). (b) "✏️ Edit party" button
  + Ctrl+Enter on the party field opens the ledger master from the bill. (c) E-way bills / e-invoices: Checks tab upload takes the
  EWB portal list or the IRP e-invoice list (Excel/CSV, matched by invoice no. → bk_vm <pid>_ewb / <pid>_einv); the EWB check skips
  matched invoices; the bill print shows IRN / Ack / QR / e-way bill no. from them when Tally has none. Most bills in Tally carry no
  IRN / EWB (made on the portals). (d) Print: buyer / consignee state from the party (GSTIN → state field), not the voucher's stored ps.
- (76) 10-Dec-2026 User: e-invoices / e-way bills ARE made in Tally and print there, but did not reach the books. Neither the voucher
  collection nor the Day Book export carried them. tlVchEinv asks separately (this + last FY) for GUID + IRN, IRNACKNO, IRNACKDATE,
  IRNQRCODE / SIGNEDQRCODE, EWAYBILLDETAILS.LIST (falls back to smaller field sets if Tally rejects one) and appends them to each
  voucher by GUID before parsing; vouchers missing them are re-imported (existing irn/ewb trigger). Year fingerprint prefixed "e2|"
  so every year is brought once more. Not yet seen on the user's Tally — check the next data file for x.irn / x.ewb.
- (77) 10-Dec-2026 To stop guessing which Tally fields exist: once a day, after the current year is applied, tlRawSample exports
  Tally's complete object (TYPE Object, FETCH *) of the latest voucher of each voucher type + one debtor ledger + one stock item and
  saves the raw XML in bk_vm <pid>_tlraw (comes with the data file). Compare every tag there with what bkTallyParse / bkTlDisp keep.
- (78) 10-Dec-2026 bk65 — the system judges from its own data:
  * GSTIN: bkPickGin takes the valid GSTIN among voucher PARTYGSTIN → latest GST registration detail → ledger PARTYGSTIN (voucher
    collection now fetches PARTYGSTIN / PLACEOFSUPPLY). bkGinFix / bkGinWhy add "probably <GSTIN> (I typed for 1…)" to the check.
  * bkScan(pid,fy): one pass over a book-year (bkIn swaps bk state) → per month tv/tax/RCM/ITC/cash + every red GST check with its
    voucher id; profit to the last full month, TDS/TCS and advance tax paid (ledger movements), sales, cash share, open to-dos.
  * GSTR-1/3B proof: RCM 3.1(d) and ITC 4(C) compared with books (✖ on difference), cash 6.1 shown (⚠ only); books errors listed under
    the proof, each opens its voucher (bkJumpV).
  * Advance tax task: amount to deposit from the books of all the client's GSTINs, regime select (kept per client), 15/45/75/100%.
  * Financial statements task: next step from the books (12 months in, Dr=Cr, suspense, to-dos), cash flow / CARO / tax audit need,
    AGM + AOC-4 / MGT-7 timing.
  * Notices: NT_KB rules (GST / IT / TDS / ROC / PF forms and sections) + key lines read from the PDFs (text saved once on the notice),
    time limit from "within N days" or the usual legal limit; template reply draft when Claude is not available.
  * Dashboard: "Close these first" ranked list (notices → late filings with fee → due this week → books errors grouped per party → to-dos
    → approvals); approvals list folded.
- (79) 10-Dec-2026 bk66 — every ledger (P&L and Balance Sheet, not only expenses) shows "What this ledger tells you": plain sentences
  (amount, monthly pattern fixed / variable / one-off, spikes, main parties, per ₹100 of sales, effect of 10% saving; for BS ledgers
  opening → closing balance, in / out, lowest month-end, tax / suspense / cash warnings), a labelled monthly chart and the top parties.
  Party ledgers keep their own card. Back (Esc) now returns to the earlier screen with the period it had (renderBk stores bk._cur.per).
- (80) 10-Dec-2026 All-states view: the blue header only on overview / TB / BS as one line with state links; branch net shown only as a
  red warning in plain words when the states' mutual accounts do not cancel. Hard-coded client to-do list removed from the code
  (to-dos live on each book); history scrubbed.
- (81) 10-Dec-2026 Print / PDF of reports drops warnings (.warn, .bkWarn, red notes, books-error boxes); they stay on screen.
- (82) 10-Dec-2026 Full vouchers per Tally company: Day Book "full" months are remembered in tl.dbk2 with tl.dbk2co (the Tally company
  they came from); a different company (e.g. after re-linking from a group company) brings every month again, 6 months a run.
  A voucher is taken again whenever any detail field from Tally (gst.x) is new or different. E-way bill: number from any EWAY…NO tag,
  date, valid upto, distance, mode, transporter id / name, supply type, dispatch-from; shown in the invoice print's e-way box.
  Before each push: git grep -F -f <patterns built from the data files> must be empty (patterns file kept outside the repo).
- (83) 10-Dec-2026 tlFixLink (runs before every sync): if the linked Tally company is a group company, has several GSTINs, is not
  open, or lacks the book's GSTIN, the company holding only the book's GSTIN (this FY's by name when several) is linked by itself
  (meta map + tl, tl.by="auto", tl.was = old). If none is open, the Tally box says which company to open.
- (84) 10-Dec-2026 FIFO / last-purchase costing (bkCmVal): stock brought in by journal / stock journal / other inward lines with a
  value is a cost layer (it was valued at 0, which cut closing stock and showed a false loss). No layer and no opening → average kept.
  Raw sample: each voucher type (and 4 older sales invoices) is taken from the Day Book of its own date in Tally's full export
  (the Object-by-GUID request is refused by Tally).
- (85) 11-Dec-2026 Roadmap v2 (`_dev/ROADMAP.md`, reviewed by a separate Claude), phase prompts (`_dev/PHASE_COMMANDS.md`),
  project rules (`/rules.md`: a prompt is COMPLETE only when executed, errors fixed, `_dev/check.sh` passes, deployed, reported).
  `_dev/check.sh` = the one gate: syntax, build, full suite (APP env points the suite at `_dev/index.html`), leak guard over
  files and history (private pattern file via LEAK_PATTERNS), no attribution lines. A generic test name that matched a party
  name was renamed in a Python test and in history.
- (86) 11-Dec-2026 Roadmap Part B — Compliance (C0–C8, reviewed by a separate Claude: extend existing readers / logs, TDS then ITR first, fixes first, owner-confirmed extensions, DSC up) and compliance phase commands C-1…C-7.
- (87) 11-Dec-2026 `/CLAUDE.md` (start here for every chat), Hindi how-to + status table at the top of `_dev/PHASE_COMMANDS.md`.
  `check.sh` takes the owner's Data files as they come (.json.gz) and builds the leak-pattern list from them by itself.
  Suite loads only FY 2025 onward and drops the raw Tally sample (browser storage limit with the newest files).
  Fix found by the gate on the newest files: item costing (FIFO / last purchase) is now applied to the period's opening
  (closing of the day before) as well as its closing, so months add up to the year.
- (88) 11-Dec-2026 Privacy guards: _dev/idscan.sh (any GSTIN / PAN / e-mail not in _dev/allowed_ids.txt stops the push; runs as git pre-push hook via _dev/hooks, set by check.sh), rules.md §3 widened (staff names, data read from the owner's apps, public repo). Staff name in two tests and sample gmail / .cn addresses in the app and tests replaced with made-up ones; history scrubbed.

- 11 Dec: ROADMAP.md — added everything from the Nov compliance chat into Part A / Part B (built list incl. gr / fp / lq / yrTag / WHATS_NEW; M4.5 GST-check gaps; C4 file lists for TDS / ITR; C3.4 FS real test; C5.5–6 WhatsApp invite, e-mail reminders; C6.3–4 client upload link, client e-mails; C2.3 owner decision on law updates; M8.4a one rules batch). History rewritten on the owner's request to remove real amounts and a client invoice series (test now uses INV/MH/).
- (89) 21-Dec-2026 `/bill2tally/` — standalone download page for the Bill2Tally Windows software (Download, Share by e-mail with a
  ready mail text, Copy link, latest version read from this repo's Releases). Does not touch the app (`index.html` / `_dev`).
  The installer is built in the private repo and published to this repo's Releases (tag `bill2tally-vX.Y.Z`, asset
  `Bill2Tally-Setup.exe`) once the owner adds the RELEASES_TOKEN secret + RELEASES_REPO variable there.
- (90) 21-Dec-2026 `/bill2tally/licences.json` — signed daily licence list read by Bill2Tally once a day (code ids, status, dates only; no client names). Replaced by the owner from the software's "Licence codes" page.
- (91) 22-Dec-2026 Log-in life of a tab (site only: `_dev/site/shim.html`, `404.html`; the app source is unchanged). Owner reported: tab closed and
  opened again = still signed in. Cause: the browser gives a re-opened tab its old sessionStorage (where Firebase keeps the login).
  * Login is kept only for a real refresh: `pagehide` stamps `__site_left`; on load it counts only if the old page left as this one began
    (gap < 3 s, not a back/forward/restore load). Phone tab dropped by the browser to save memory (`document.wasDiscarded`) also stays in.
    `404.html` passes the stamp on, so a refresh on a client portal works. Copied tab, back to the site after leaving it = password again.
  * Idle time is checked before activity is counted (after sleep the first mouse move used to revive the login); also checked when the tab is shown.
  * Log out in one tab logs out the same ID in all tabs of that browser (`__site_outall`). `?sync=1` agent is exempt from all of this.
  * Test: `_dev/tests/session_test.py` (real Firebase sign-in library, mocked server, fake database, real browser restart): new site 0 failed, old site 8 failed.
  * Not done: after log-out Firestore's saved copy of the data stays in the browser (IndexedDB) — owner to decide (ROADMAP M8.6).
    `check.sh` not run (needs the two Data files). Old version kept as git branch `backup-2026-12-22-before-session-fix`.
- (92) 22-Dec-2026 Roadmap only: M8.6 (clear saved copy at log-out) marked LATER; M8.7 added — plan to move source and planning to a private repository.
- (93) 22-Dec-2026 New look, opt-in (site only; `_dev/index.html` unchanged). `_dev/look/look.css` (everything under `html.lk`), `look.js` (menu icons, phone
  bottom bar with "More", account buttons moved into the top bar), `icons.woff2` = one-colour Noto Emoji subset (OFL; remake with `make_icons.py`;
  coloured status dots are left out on purpose), text font IBM Plex Sans Devanagari (Google Fonts). `build.py` joins them; class set in <head>.
  Desktop: dark top bar, left menu (Compliance menu / Accounts menu in the same place). Phone: bottom bar. No feature, data or rule touched.
  Checked with sample data on 390 and 1366 px in both looks: no sideways scroll, no new page errors; session_test 0 failed. `check.sh` not run
  (Data files needed). Not seen with the owner's real data or on a portal with its own colour. Also: "Firms" button now follows the language.
- (94) 22-Dec-2026 Dashboard, new look only: `dsTabsHtml` / `dsGroups` (most important lines; tabs notices / GST / TDS / income tax / ROC / … / approvals / books;
  same client + same return = one line with a button per month · state). Old look keeps `dsPrioHtml`. The late list under "What's pending now" is folded in the new look.
  Fee estimates corrected in both looks (`dsAmt`, `dsFee`): GSTR-1 / 3B stop at ₹10,000, GSTR-4 / CMP at ₹2,000; TDS deposit shows 1.5% a month interest (it wrongly showed
  s.234E ₹200/day, which is for the TDS return); DPT-3 / ADT-1 "up to 12 times the normal fee" (₹100/day is only AOC-4 / MGT-7); DIR-3 and MSME no per-day figure.
  Test: `_dev/tests/dash_tabs_test.py` 26 passed, 0 failed (made-up data, phone + computer). `check.sh` not run (Data files needed).
- (95) 22-Dec-2026 Accounts showed "Books for this client have not been started yet" for an existing client (all states together). The owner's exact cause is not known yet; found in the
  code: every failed read (no connection, refusal, daily limit) was swallowed and shown as "not started", and a failed or empty result was kept in the cache (`__consC`), so opening again
  stayed empty. Now (both looks): `bkTry` (second try; an empty answer from this browser's own store = not reached), `bkErrHtml` (reason in words + code + Try again), a failed read never
  replaces good figures and is never cached, a red line when one state's books or vouchers are missing from the totals (`#bkPart`), books found by GSTIN when the client id changed
  (all-states view), and `bkFoundList` = the books that do exist in this firm when the chosen client has none. "Start books" shows only after the server has answered.
  Test: `_dev/tests/books_open_test.py` 14 passed, 0 failed (old site fails it). `check.sh` not run (Data files needed). Next: ask the owner for the text / [code] now on the screen.
- (96) 22-Dec-2026 After (95) the owner's screen stayed on "Loading…" (one state). Firebase answers a plain public request from outside, so neither an outage nor the daily limit; the live
  connection in his browser hangs (as on 26 Nov). Cause in his browser not confirmed (another tab holding the connection, extension, antivirus). New: `window.__siteRest` in the shim =
  read-only plain requests with the same sign-in and rules. One state: no confirmed answer in 4 s → book + vouchers fetched directly; all states: `bkGetBook` / `bkGetBooks` / `bkGetVm` give up on the
  live read after 5 s and go the direct way (at once for the next 2 minutes). A note says the figures were fetched directly; code `[blocked]` = the browser / network lets nothing through.
  Only the Accounts books use it; saving still needs the live connection. Tests: books_open_test 23 passed, dash_tabs_test and session_test 0 failed. Not tested in his browser.
- (97) 22-Dec-2026 `check.sh` run with the owner's two Data files: **COMPLETE** (145 passed, 0 failed, leak guard over the full history clean) — covers changes 91–96, which had been pushed
  without it. The files also show: the second state's book holds 563 vouchers that belong to the first state (same Tally GUIDs; all saved on 9 Dec 2026, 14:00 IST; FY 2021-22 456,
  2022-23 5, 2023-24 36, 2024-25 32, 2025-26 34; none in FY 2026-27; nothing wrong saved after 9 Dec). 107 of them are in the app's own "not in Tally — view / remove" list; the 456 of
  FY 2021-22 are not, because the sync checks years from 2022-23 only. Nothing was removed: waiting for the owner. Both books: every voucher balances.
- (98) 22-Dec-2026 Owner's OK: the new look is now everyone's look (`LOOK="new"` in `_dev/site/build.py`). The old look stays in the 👤 menu ("Old look") and is remembered per browser; people who
  had already chosen keep their choice. Checked on phone + computer sizes: main site, a client portal with its own colour, switching both ways while signed in; dash_tabs, books_open and
  session tests 0 failed; `check.sh` COMPLETE. The version before this = git branch `backup-2026-12-22-old-look-default`.
- (99) 23-Dec-2026 Law updates: 7 added to `law_updates.json` (4–21 Dec). The weekly Claude task wrote only into the Claude app, never here, and had been switched off with the owner's
  other scheduled tasks on 18 Dec (`account_contained`). Owner asked for it to feed this site. NOT DONE YET: the system lets only the owner turn it back on (claude.ai in a browser, after checking nobody else made or changed it).
  Task and its instructions are unchanged; after he turns it on, add the `law_updates.json` + push step, run it once and check the site. Till then the feed is filled by hand in a chat.
- (100) 23-Dec-2026 Weekly law task → this site: written as ROADMAP C2.5 at the owner's request. Changing only its instructions was refused too while it is off; waiting for him to turn it on.
- (101) 23-Dec-2026 Weekly law task turned on by the owner and told to push here. Its test run did not push (cause unknown, see ROADMAP C2.5).
- (102) 23-Dec-2026 The app decides which client a law change concerns (ROADMAP C2.6). No tags are needed in `law_updates.json`: `lawFit(u,p)` reads who / title / sum / act (English) — so `who`
  must say plainly whom it is for, and goods must carry their HSN. Law screen: For my clients / Needs my answer / Not for my clients / All; reasons and yes / no buttons in the update.
  8 more entries that had been left out were added (55 now), among them Delhi and Maharashtra labour rules. The CBDT order of 17 Dec concerns PF trusts (the Claude app's list words it wrongly).
  Tests: R38 in `tests_rules.js`, `_dev/tests/law_match_test.py` (built site, phone + computer). Before this = branch `backup-2026-12-23-before-law-match`.
- (103) 23-Dec-2026 9 more updates (64 in all) taken from the weekly task's second test run, which again did not push (ROADMAP C2.5). Two of them (DOTP / DEHCH from Korea, Chandigarh OSH rules) were checked
  against other sources; the customs tariff values, Circular 57/2026 and Instruction 30/2026 are as the task wrote them.
- (104) 23-Dec-2026 ROADMAP Part C added at the owner's request (orders, purchase, MRN, stock costing: O0–O7, phases O-1…O-8). Plan only, no code changed. `check.sh` not run (Data files needed); id scan OK.
  Version before this = branch `backup-2026-12-23-before-orders-roadmap`.
- (105) 23-Dec-2026 Orders, purchase, MRN, stock value (ROADMAP Part C) first version, on branch `orders-part-c` only; main / the live site unchanged. New data: `bk_ord/{pid}_{yyyy-mm}` and `bk_ord/{pid}_set` (covered by the present
  rules, no paste needed). Bills are made in the normal voucher form and tied to the note through `inv` on the order record; nothing of the old vouchers, stock or reports is changed (310 lines added, 0 removed).
  Tests: orders_test 63 passed, 0 failed; orders_site, books_open, dash_tabs, session, law_match 0 failed; the 91 rule checks of `tests_rules.js` that need no Data file passed, same as before.
  `check.sh` NOT run (needs the owner's two Data files) → INCOMPLETE until then. Block names: bk66 was taken already, the new block is ORD-PARTC.
- (106) 23-Dec-2026 Branch `orders-part-c`, owner's points from the trial: "New" button on the MRN and delivery-note pages (choose the pending order), order / received before / now / balance and difference from the challan on the MRN,
  list of MRNs inside the PO (delivery notes inside the SO), next number shown on the form; a rupee order no longer multiplies by an exchange rate typed by mistake. Tests: orders_test 71 passed, 0 failed. Still not live; `check.sh` waits for the Data files.
- (107) 23-Dec-2026 Branch `orders-part-c`: English button names of the orders pages made plain (owner asked for English as the basic language; the app already starts in English for a new browser). orders_test 71 passed. Not live.
- (108) 23-Dec-2026 Branch `orders-part-c`, owner's second round from the trial (list in ROADMAP Part C status). Other items have the id `~name|unit` inside order records only; they never reach the stock. orders_test rewritten: 98 passed, 0 failed.
  Mail opens as a draft by link (Outlook web / Outlook.com / Gmail / mail app); the links were checked by their text, not in a real mailbox. Still not live; `check.sh` waits for the Data files.
- (109) 23-Dec-2026 Branch `orders-part-c`, second look asked by the owner. Found and fixed: pages took up to 22 s with 3,500 records (lists are now kept until the data changes, ~0.1 s); other items (pens) went to the Purchase ledger (now an expense ledger must be chosen);
  an MRN could not be cancelled after its bill was deleted; rejected returned goods counted as free stock; an edit could overwrite someone else's change; the "Data file" left the orders out (new key `ord`); a bill whose party was changed lost its tie silently;
  the Outlook.com personal link was dropped (reports say it does not fill the draft). Tests: orders_test 114 passed; orders_site, books_open, dash_tabs, session, law_match 0 failed; 91 rule checks passed.
  Known: two people saving at the same second can get the same number; rights and limits hold on the screen only (rules batch); Outlook drafts not tried in a real mailbox; real data not tried.
- (110) 23-Dec-2026 Branch `orders-part-c`, owner's rule for numbers: who saves first gets the first number, the next one the next. `odPut` gives the number inside a Firestore transaction (counter `bk_ord/{pid}_no`; `runTransaction` added to the shim); the form shows the expected number
  "(final on save)". Changes of an existing record go through a transaction too: a record changed meanwhile is never overwritten; small additions (bill tied, draft opened) are put on the newest copy. Needs a connection to save a new order.
  Tested with a pretend database that repeats a clashing transaction like the real one (4 people saving together): orders_test 114 passed, all site tests 0 failed. Known gap of (109) on equal numbers is closed for orders; voucher numbers of the books work as before.
  Firestore rules for rights and limits (O0.6): NOT written. The emulator could not be downloaded here (storage.googleapis.com is not allowed), and untested rules must not go to the owner.
