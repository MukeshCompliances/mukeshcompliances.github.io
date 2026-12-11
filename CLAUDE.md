# Start here (for every Claude chat on this project)

1. Read `/rules.md` — the project rules. They decide when a prompt is COMPLETE or INCOMPLETE.
2. The plan is `_dev/ROADMAP.md` (Part A accounts, Part B compliance). The ready prompts are `_dev/PHASE_COMMANDS.md`;
   its status table at the top shows which phase is next. After a phase is COMPLETE, update that row (date, test count).
3. History of every change: `_dev/HANDOVER.md` (read sections 1–3 and the last 60 lines).
4. The one gate: `_dev/check.sh`. It needs the owner's two Data files (one per state, `.json.gz` straight from the app's
   "Data file" button) — ask him to upload them at the start of the chat, then run:
   `BOOK_A=<file of one state> BOOK_B=<file of the other state> ./_dev/check.sh`
   The leak guard builds its pattern list from those files by itself. Never copy the files into the repository.
5. The owner (Mukesh) writes Hinglish / Hindi, often by voice. Reply in simple Hinglish, result first, numbered steps.
   Commits under his name only, no AI attribution lines. The repository is public: no client data anywhere.
