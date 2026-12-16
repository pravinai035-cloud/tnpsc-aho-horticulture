# Confirmed personal ChatGPT progress payload

The personal ChatGPT workflow is documented in [PERSONAL_CHATGPT_PROGRESS_WORKFLOW.md](./PERSONAL_CHATGPT_PROGRESS_WORKFLOW.md). Do not submit a study payload until the student has reviewed the proposed changes and explicitly approved them.

## Required study fields

- `update_id`: unique 8–80 character identifier using letters, digits, underscore or hyphen.
- `study_date`: YYYY-MM-DD.
- `student_confirmation`: literal boolean `true`, set only after explicit approval.
- `confirmation_summary`: concise record of what the student approved.
- `topic_updates`: one or more exact Code 432 topic IDs, with status `In Progress` or `Completed`.
- Every `Completed` topic must also have `completion_confirmed: true`.

Optional session fields: `duration_minutes` (integer 0–1440), `summary`, `weak_topic_ids`, and `revision_topic_ids`. Weak topics require answer-level evidence or explicit student identification. Revision IDs require a confirmed revision request.

## MCQ evidence

If an evaluated MCQ test is submitted, include `test_id`, `question_count`, `correct`, `incorrect`, `unanswered`, and an `answers` array containing exactly one record per question. Each answer record must contain:

- `question_no`: sequential integer starting at 1.
- `topic_id`: exact topic ID from the Code 432 database.
- `question_text`: actual question text.
- `selected_answer`: A–D, or empty string for unanswered.
- `correct_answer`: A–D.

The automation derives Correct/Incorrect/Unanswered from selected and correct options and verifies the computed totals against the aggregate counts. Question-level rows are stored in `progress/MCQ_ANSWERS.csv`; aggregate tests are stored in `progress/MCQ_HISTORY.csv`. Legacy MCQ scores without question-level evidence remain unchanged.

## Processing

Use `automation/personal_chatgpt_sync.py`, not the lower-level processor directly. It reads `prompts/CURRENT_STATUS.md` before each update, enforces confirmation, validates MCQ answer detail and calls the append-only progress processor. Duplicate update IDs and MCQ test IDs are rejected. All writes and generated snapshots stay on `automation/personal-chatgpt-progress-sync`; never write to `main`.
