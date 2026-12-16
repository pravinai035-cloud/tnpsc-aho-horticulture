# Personal ChatGPT → GitHub study-progress workflow

## Operating model

This is a conversation-driven workflow for ordinary personal ChatGPT, not a Custom GPT Action and not an always-on background agent. The connected GitHub integration performs repository reads and writes when ChatGPT invokes it. GitHub Actions validates and regenerates repository snapshots after inbox submissions. ChatGPT must not claim a write or validation succeeded until it has read the resulting commit and files back.

## Required phrase

When the student says **“Save today's study progress”**, ChatGPT must:

1. Read `prompts/CURRENT_STATUS.md` from the current feature branch before preparing any update.
2. Resolve every reported topic against `syllabus/TOPIC_DATABASE.json` (Code 432). If an ID is ambiguous, ask one clarification question and do not write.
3. Summarize only the session facts actually supplied: topic coverage, duration if stated, MCQ counts if evaluated, weak topics supported by answer-level evidence, and revision requests.
4. Show the exact proposed record changes and resulting topic statuses.
5. Ask for explicit student approval. Do not write before approval.
6. After approval, submit one uniquely identified JSON payload to `progress/inbox/` on `automation/personal-chatgpt-progress-sync`. Set `student_confirmation: true`; every topic set to Completed must also carry `completion_confirmed: true`.
7. Read the new commit and every changed file back. Confirm the branch head, check validation workflow results where available, and report the new completion percentage calculated from the 131-topic database.
8. If a write, workflow, or verification fails, report the exact failure and stop. Never fall back to `main`.

## Confirmation and evidence rules

- A proposed change is not confirmation. The student's explicit approval must occur before the GitHub write.
- A topic is Completed only after explicit confirmation that the topic is finished. In Progress means the student confirmed some study but not full completion.
- Do not write a Not Started update for a topic that was not studied; untouched topics remain as they are.
- Never infer study from teaching, assigned coverage, elapsed time, or a quiz being generated.
- MCQ fields are recorded only when the student has submitted answers and ChatGPT has evaluated them. Supply one question-level answer object per question, including question number, exact topic ID, question text, selected option, and correct option. Use an empty selected_answer only for an unanswered question. The automation recalculates results and requires the per-question totals to match the submitted aggregate. Never infer missing answers.\n- Question-level results are stored in progress/MCQ_ANSWERS.csv and validated against progress/MCQ_HISTORY.csv. Historical tests without question-level detail remain historical and are not fabricated.
- Weak-topic IDs require actual question-level evidence or an explicit student-identified weakness. The historical legacy test has no question-level mapping and must not be retroactively assigned weak topics.
- Revision entries are written only when the student requests or confirms revision.
- Preserve append-only history. Duplicate update IDs and duplicate MCQ test IDs are rejected.
- Use the exact IDs in the syllabus database. Topic-title similarity alone is not sufficient when more than one topic could match.

## Payload format

```json
{
  "update_id": "session-YYYYMMDD-uniqueid",
  "study_date": "YYYY-MM-DD",
  "student_confirmation": true,
  "confirmation_summary": "Student approved the proposed update.",
  "topic_updates": [
    {
      "topic_id": "U01-002",
      "status": "In Progress"
    },
    {
      "topic_id": "U01-003",
      "status": "Completed",
      "completion_confirmed": true
    }
  ],
  "duration_minutes": 45,
  "summary": "Only confirmed facts from the session.",
  "mcq": {
    "test_id": "test-YYYYMMDD-uniqueid",
    "question_count": 2,
    "correct": 1,
    "incorrect": 1,
    "unanswered": 0,
    "answers": [
      {"question_no": 1, "topic_id": "U01-003", "question_text": "Question one?", "selected_answer": "A", "correct_answer": "A"},
      {"question_no": 2, "topic_id": "U01-003", "question_text": "Question two?", "selected_answer": "B", "correct_answer": "C"}
    ],
    "weak_topic_ids": ["U01-003"]
  },
  "weak_topic_ids": ["U01-003"],
  "revision_topic_ids": ["U01-002"]
}
```

Omit optional fields when not known. Do not use example values as real study data. The MCQ block is optional and must be omitted unless a real test was evaluated. `weak_topic_ids` and `revision_topic_ids` are optional.

## GitHub branch and validation

- All automation writes target `automation/personal-chatgpt-progress-sync`.
- Never push, create files, or commit directly to `main`.
- `automation/personal_chatgpt_sync.py` is the confirmation-gated entry point. It reads the latest `prompts/CURRENT_STATUS.md` before each invocation, validates the confirmation fields, and delegates record processing to the existing validator/ledger generator.
- `tests/fixtures/personal_sync_healthcheck.json` is a deliberately non-mutating test fixture. It does not represent a study session and must never be counted as progress.
- The workflow runs unit tests, runs the healthcheck, validates Code 432 records, regenerates both status snapshots and the dashboard, then commits generated records only on this feature branch.
- GitHub Actions scheduled workflows run only when the workflow exists on the default branch. Since this work is intentionally not merged, the schedule is not active. Manual/conversation-triggered sync remains available on the feature branch.
- The completion percentage is Completed topics ÷ 131 × 100. In Progress and Skipped topics do not count as complete.

## Personal ChatGPT limitations

The phrase above is a conversational protocol, not a server-side trigger. Personal ChatGPT cannot continuously monitor this repository or run a workflow while the conversation is closed. Each save requires the user to initiate the phrase, review the proposed changes, and approve them. The connected GitHub integration has verified write capability in this conversation, but this does not configure a reusable Action inside every future personal ChatGPT chat. In a future chat, first verify that the GitHub connection is available; if not, do not claim a write occurred.

## Test procedure

Run:

```bash
python -m unittest discover -s tests -v
python automation/personal_chatgpt_sync.py tests/fixtures/personal_sync_healthcheck.json
python automation/validate_syllabus.py
python automation/generate_dashboard.py
python automation/sync_current_status.py
```

The healthcheck must return `status=healthcheck`, `current_status_read=true`, and `progress_changed=false`. It must not append to topic completion, daily logs, MCQ history, weak topics, revision logs, or sync events.
