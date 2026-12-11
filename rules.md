# Rules for every change to this project

Read this before doing anything. These rules apply to every prompt, every phase and every person or AI working on the project.

## 1. When a prompt counts as COMPLETE

A prompt / task is **COMPLETE only when all of these are true**:

1. **Executed** — every instruction in the prompt was actually carried out (code written, files changed, deployed where asked).
   Nothing is "planned", "suggested" or "left for later".
2. **Errors resolved immediately** — any error seen while working (syntax error, console error, failed build, failed
   test, wrong figure) is fixed in the same task before moving on. No known error is left behind.
3. **Tests run and passed** — `_dev/check.sh` was run after the last change and printed `COMPLETE`
   (syntax + build + full test suite with 0 failed + leak guard + no attribution lines).
4. **New rule = new test** — every new rule or fix adds at least one test that fails without it and passes with it.
5. **Deployed** — the agreed places are updated (site via build + push; Claude app via publish) when the prompt asks.
6. **Reported with proof** — the reply states what was done, the test count (e.g. "151 passed, 0 failed") and anything
   that could not be checked here, in plain words.

**If even one of these is missing, the prompt is INCOMPLETE.** Say so plainly at the top of the reply:
`INCOMPLETE — <what is missing>` and keep working on it. Never call partial work done.

Not allowed: skipping, disabling or weakening a test to make it pass; marking a task done while a test fails; claiming
"everything is taken from Tally / everything works" without checking real data.

## 2. Accounting rules

1. Every figure is calculated from synced vouchers and masters. Tally's own reports may be used only to **verify**
   (kept privately, outside this repository), never to replace our calculation.
2. Behave and look like Tally wherever Tally has a behaviour.
3. Add rules one at a time; each rule must keep all earlier tests passing.
4. Before a change that moves figures (stock, GP, BS), compare with the saved baseline and list every difference with its cause.

## 3. Confidential data

1. Never put client names, staff names, GSTINs, PANs, amounts, invoice / IRN / e-way numbers, emails or real data files in this
   repository, in tests, in commit messages or in any public place. Tests use made-up data or private files passed by
   environment variables (`BOOK_A`, `BOOK_B`).
2. Two guards, both must pass (a match = INCOMPLETE and nothing is pushed):
   - `_dev/check.sh` leak guard: every name / GSTIN / PAN / IRN / e-way number found in the owner's Data files is searched
     in every tracked file **and the whole git history**.
   - `_dev/idscan.sh` (also runs before every `git push` through `_dev/hooks/pre-push`): any GSTIN, PAN or e-mail that is
     not in `_dev/allowed_ids.txt` stops the push. Only made-up or official sample values may be added to that list —
     never a real one.
3. Names of the owner's staff are confidential too — tests use "Test Staff".
4. Anything read from the owner's apps or files (notices, Tally, Firebase, the Claude app's data) stays in the chat or in
   private files; it is never written into the repository, a test, a commit message or HANDOVER.
5. Never ask for or accept passwords, OTPs or API keys in chat. The owner logs in himself.
6. The Tally Bridge key never goes into the repository.
7. The repository is public until the owner makes it private: everything pushed is visible to anyone, at once and in history.

## 4. Git

1. Commits are made under the owner's name: `Mukesh <mukeshcompliances@users.noreply.github.com>`.
2. No AI attribution lines (`Co-Authored-By`, session links) in commit messages.
3. Never force-push or rewrite history unless the owner asked for it (scrubbing confidential data counts as asked).

## 5. Working with the owner

1. Reply in simple Hindi / Hinglish, result first, numbered steps for anything he must do, exact button names.
2. Do the work without asking when the decision can be made from the code, the data or these rules.
3. Be honest about what was and was not tested.
4. Keep every existing feature unless the owner asks to remove it.
5. Record every change in `_dev/HANDOVER.md` (no client data there either).

## 6. Where things are

- App source: `_dev/index.html` → build: `cd _dev/site && python3 build.py` → copy `out/index.html` to `/index.html`.
- Gate: `_dev/check.sh` (needs `BOOK_A`, `BOOK_B` = the owner's two Data files, uploaded in the chat; leak patterns are built from them).
- Start of every chat: `/CLAUDE.md`. Phase status: table at the top of `_dev/PHASE_COMMANDS.md` — update it after each COMPLETE phase.
- Plan: `_dev/ROADMAP.md`; phase prompts: `_dev/PHASE_COMMANDS.md`; history of changes: `_dev/HANDOVER.md`.
