# 🌱 TNPSC AHO HORTICULTURE – PREPARATION SYSTEM

## ChatGPT Repository Instructions

This repository is my permanent preparation record for the TNPSC Assistant Horticultural Officer examination.

> **IMPORTANT: Instructions for ChatGPT**  
> Whenever this public GitHub repository URL is shared in a new ChatGPT conversation, inspect the repository and use its preparation instructions and latest progress records.

---

### Required files

1. `README.md` – Repository instructions and preparation workflow.
2. `prompts/REPOSITORY_ANALYSIS_PROMPT.md` – Detailed repository analysis instructions.
3. `prompts/MASTER_PROMPT.md` – Complete TNPSC AHO preparation master prompt.
4. `prompts/CURRENT_STATUS.md` – Latest preparation progress and next starting topic.
5. `syllabus/` – Official TNPSC syllabus and syllabus checklist.
6. `progress/` – Daily logs, MCQ performance and revision records.

---

### Mandatory ChatGPT workflow

When this repository URL is provided:

#### STEP 1 – Inspect repository
Read the `README.md` and locate all relevant preparation files.

#### STEP 2 – Read preparation instructions
Read:
- `REPOSITORY_ANALYSIS_PROMPT.md`
- `MASTER_PROMPT.md`
- `CURRENT_STATUS.md`

#### STEP 3 – Verify preparation progress
Check:
- Preparation day.
- Unit-wise syllabus completion.
- Completed topics.
- Partially completed topics.
- Pending topics.
- Skipped topics.
- MCQ test history.
- Daily and cumulative scores.
- Weak topics.
- Revision status.
- Next starting topic.

#### STEP 4 – Verify syllabus coverage
Compare recorded progress against the official TNPSC Horticulture Diploma Standard Syllabus, Code 432.

#### STEP 5 – Continue preparation
- Continue from the exact next pending topic.
- Never restart preparation.
- Never assume that assigned topics were completed.
- Never mark any topic completed without my confirmation.

#### STEP 6 – Report findings
Provide a repository analysis report and identify the next topic to study.

#### STEP 7 – Wait for my command
After completing repository analysis, wait for:
`WHAT TOPICS SHOULD I COVER TODAY?`

---

### Daily progress update

- After each MCQ evaluation, generate updated versions of the required progress files.
- I will commit these updated files to GitHub.
- Always use the latest committed `CURRENT_STATUS.md` as the primary preparation status.
- Never claim that GitHub has been modified unless an actual update has succeeded.

---

### Examination rules

- Follow all 10 official syllabus units in order.
- Use TNAU Agritech as the primary technical reference.
- Prepare exactly 25 MCQs after completion confirmation.
- Use confirmed completed topics only.
- Wait for all answers before evaluation.
- Maintain separate syllabus, MCQ and revision records.

---

**FINAL OBJECTIVE:** Complete 100% of the TNPSC AHO Horticulture syllabus and achieve examination readiness.


## ChatGPT progress synchronization

See docs/CHATGPT_GITHUB_SYNC.md, docs/API_SETUP.md, docs/SECURITY.md and docs/PROGRESS_UPDATE_FORMAT.md. The Custom GPT Action specification is docs/openapi/chatgpt-progress-sync.openapi.json. Submit confirmed study outcomes to the authenticated GitHub Contents API inbox on automation/full-preparation-system; GitHub Actions validates and commits the records. Configure the fine-grained PAT in GPT Action Authentication settings. The daily consistency refresh is configured in progress-sync.yml; GitHub scheduled workflows run only from the default branch, so the schedule becomes active only after this workflow is merged into the default branch. Push-triggered sync on the feature branch works without modifying main.


## Personal ChatGPT progress workflow

For ordinary personal ChatGPT conversations, use `docs/PERSONAL_CHATGPT_PROGRESS_WORKFLOW.md`. When the student says **“Save today's study progress”**, ChatGPT must read `prompts/CURRENT_STATUS.md`, map confirmed study to Code 432 topic IDs, show proposed changes, obtain explicit approval, and only then write to `automation/personal-chatgpt-progress-sync`. The confirmation-gated processor is `automation/personal_chatgpt_sync.py`. Question-level MCQ evidence is stored in `progress/MCQ_ANSWERS.csv`.

This is a user-initiated conversation workflow, not an always-on background trigger. It does not modify `main`. See the workflow document for exact payload fields, verification steps and personal ChatGPT limitations.
