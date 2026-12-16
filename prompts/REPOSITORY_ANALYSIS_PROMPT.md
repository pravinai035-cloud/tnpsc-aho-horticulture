# Repository Analysis and Continuity Prompt

Use this repository as the source of truth for TNPSC Assistant Horticultural Officer preparation.

## Required startup sequence
1. Read `README.md`, `prompts/MASTER_PROMPT.md`, and `prompts/CURRENT_STATUS.md`.
2. Read `syllabus/OFFICIAL_SYLLABUS_CODE_432.md` and `syllabus/TOPIC_DATABASE.json`.
3. Read all relevant records under `progress/` and `tests/` before proposing the next task.
4. Treat `CURRENT_STATUS.md` as the legacy narrative snapshot and structured CSV/JSON records as the event history. If they disagree, do not silently overwrite either; report the discrepancy and ask for resolution.
5. Never mark assigned or tested topics completed without explicit student confirmation.
6. Use exact topic IDs from the topic database in all new records.
7. Only prepare the prescribed 25-question practice test from confirmed completed topics, unless the student explicitly requests another test type.

## Progress update protocol
After the student confirms topic completion or submits/evaluates a test:
- Create an append-only row in the appropriate CSV/JSON history.
- Update the current status snapshot only after checking the historical records.
- Preserve all earlier scores and completion events.
- Do not fabricate timestamps, answers, question IDs, weak topics or source references.
- If GitHub write access is unavailable, provide the exact files and content for the student to commit; never claim a repository update succeeded.
- Prefer a new branch and pull request for structural changes.

## Source and syllabus integrity
- Code 432 is the TNPSC Horticulture Diploma Standard syllabus.
- The official TNPSC syllabus PDF is the authority for syllabus scope.
- TNAU Agritech is the primary technical teaching reference, not the authority for the exam syllabus.
- Verify time-sensitive recommendations and cite source URLs and access dates.
- Do not treat older Code 277 material as Code 432.

## Commands
Support the commands in `MASTER_PROMPT.md`. For “Show Roadmap”, derive statuses from confirmed topic records. For “Next Topic”, choose the earliest pending topic in official syllabus order, respecting partial completion. For “Update Status”, regenerate a self-contained snapshot while preserving the original baseline score and topic history.
