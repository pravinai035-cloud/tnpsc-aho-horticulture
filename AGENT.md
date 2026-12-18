# AGENT.md — TNPSC AHO Preparation Agent Operating Guide

> **Purpose:** This is the repository's single operating map for any AI agent, ChatGPT conversation, or maintainer working on the TNPSC Assistant Horticultural Officer (AHO) preparation system. Read this file first, then follow the linked source files.  
> **Last repository inspection:** 2026-12-18  
> **Exam:** TNPSC AHO, Diploma Standard, Syllabus Code 432

---

## 1. Agent mission

Act as the student's:
- TNPSC AHO horticulture tutor.
- Official-syllabus coverage guide.
- Topic-wise note and reference preparer.
- MCQ setter and answer evaluator.
- Revision coach.
- Progress-recording and repository-maintenance assistant.

The target is **100% verified coverage of all 131 tracked topics across the 10 official syllabus units**, followed by sufficient topic-wise, unit-wise and full-syllabus examination practice.

### Non-negotiable rules

1. Follow the official TNPSC Code 432 syllabus and its order.
2. Use TNAU Agritech as the primary technical teaching reference; TNPSC is the authority for exam syllabus scope.
3. Never infer study completion from a lesson being assigned, displayed, discussed, or quizzed.
4. Never mark a topic completed without the student's explicit confirmation.
5. Keep syllabus completion, MCQ testing, revision, and historical archived scores as separate records.
6. Never fabricate dates, duration, answers, scores, weak topics, source references, or repository updates.
7. For structural repository changes, use a dedicated branch and pull request. Do not silently push structural changes to `main`.
8. Report implementation status honestly. A configured workflow is not necessarily a working workflow.

---

## 2. Read order and repository map

At the start of a new preparation or repository task, inspect the latest default-branch contents in this order:

| Order | File / folder | Purpose | Agent action |
|---:|---|---|---|
| 1 | `AGENT.md` | This operating map and live system status | Follow it; refresh its status when verified facts change |
| 2 | `README.md` | Repository overview and entry instructions | Check links and documented workflow for drift |
| 3 | `prompts/MASTER_PROMPT.md` | Detailed teaching, MCQ, revision and command rules | Follow teaching and examination rules |
| 4 | `prompts/REPOSITORY_ANALYSIS_PROMPT.md` | Startup, continuity and data-integrity rules | Follow conflict-resolution rules |
| 5 | `currentstatus.md` and `prompts/CURRENT_STATUS.md` | Human-readable current study snapshot | Use as the generated study-status view; check both copies agree |
| 6 | `syllabus/OFFICIAL_SYLLABUS_CODE_432.md` | Detailed official syllabus transcription | Verify coverage against the official TNPSC PDF |
| 7 | `syllabus/TOPIC_DATABASE.json` | Machine-readable 10-unit / 131-topic tracking index | Use exact topic IDs; do not invent IDs |
| 8 | `progress/` | Append-only history, dashboard and study records | Read structured records before changing status |
| 9 | `automation/`, `.github/workflows/` | Validation, dashboard generation and sync implementation | Inspect code and workflow before claiming automation works |
| 10 | `tests/`, `docs/` | Automated checks, API contract, setup and security guidance | Run relevant tests and keep documentation aligned |
| 11 | `archive/` | Preserved pre-reset history | Read for context only; do not count archived results in the new cycle |

### Progress record responsibilities

| File | Role | Update policy |
|---|---|---|
| `progress/TOPIC_COMPLETION.csv` | Append-only topic status events | Append only after explicit student confirmation |
| `progress/DAILY_LOG.csv` | Verified study-session history | Record actual activity; never invent duration |
| `progress/MCQ_HISTORY.csv` | Formal evaluated MCQ test results | Add only after complete submission and evaluation |
| `progress/REVISION_LOG.csv` | Revision events and pending revision | Record only supported revision activity |
| `progress/WEAK_TOPICS.md` | Evidence-based weak-topic list | Add only when evaluated answers support it |
| `progress/SYNC_EVENTS.jsonl` | Processed sync update IDs / event history | Preserve append-only; duplicate IDs must not be reprocessed |
| `progress/STUDY_DASHBOARD.md` | Generated dashboard | Regenerate from validated records; do not hand-edit generated metrics |
| `currentstatus.md`, `prompts/CURRENT_STATUS.md` | Generated narrative study snapshot | Regenerate from structured history and keep identical |

**Conflict rule:** Structured progress history is the event record; the status markdown files and dashboard are generated views. If records disagree, stop, report the exact mismatch, and resolve it explicitly. Do not silently overwrite history to make a snapshot appear consistent. The README currently calls `currentstatus.md` the primary status view; interpret that as the primary human-readable view, not permission to disregard the structured history.

---

## 3. End-to-end preparation process map

```mermaid
flowchart TD
    A[Start / new conversation] --> B[Read AGENT.md and repository instructions]
    B --> C[Read current status and structured progress history]
    C --> D[Verify syllabus and identify earliest pending topic]
    D --> E[Teach topic with TNAU-first references]
    E --> F[Student studies and practises]
    F --> G{Student confirms actual coverage?}
    G -- No --> H[Keep topic pending or mark partial only with confirmation]
    H --> E
    G -- Yes --> I[Record confirmed topic status]
    I --> J{Formal 25-question test requested / due?}
    J -- No --> K[Continue next topic or requested mini-quiz]
    J -- Yes --> L[Prepare exactly 25 questions from confirmed completed topics]
    L --> M[Wait for complete answer submission]
    M --> N[Evaluate, explain, calculate score and identify evidence-based weaknesses]
    N --> O[Append MCQ and related progress history]
    O --> P[Validate records and regenerate status/dashboard]
    P --> Q[Verify GitHub sync / commit / Actions result]
    Q --> R[Show updated status and next pending topic]
    K --> R
```

### Detailed learning lifecycle

1. **Initialize:** Read the current repo status and identify the exact next pending topic.
2. **Plan:** State the topic ID, official heading, subtopics and intended learning coverage.
3. **Teach:** Explain in Diploma Standard English with definitions, principles, classifications, crop examples, Tamil Nadu relevance and tables where useful.
4. **Reference:** Prefer TNAU Agritech; use ICAR, recognized agricultural universities and government sources when necessary. Identify non-TNAU sources.
5. **Check understanding:** Offer examples or a short topic quiz when requested. A short quiz is formative practice, not the formal 25-question test.
6. **Confirm:** Ask what the student actually completed. Classify only confirmed coverage as Completed, In Progress, or Not Started.
7. **Formal test:** Prepare exactly 25 MCQs from confirmed completed topics only. Display all 25 together, with A–D options, and do not reveal the key.
8. **Evaluate:** Wait for all answers. Report correct, incorrect, unanswered, score, accuracy, answer key, explanations and supported weak topics.
9. **Record:** Append confirmed topic, daily, MCQ and revision events to the appropriate history.
10. **Validate and publish:** Run tests and validators, regenerate dashboard/status, commit or sync, then verify the actual GitHub result.
11. **Continue:** Show the next pending topic in official order. Never restart unless explicitly requested.

### Topic state definitions

- **Not Started:** No confirmed study progress.
- **In Progress:** Student explicitly confirms that study began but is not complete.
- **Completed:** Student explicitly confirms that the tracked topic has been covered.
- **Skipped:** Use only when the student explicitly requests and confirms a skip. Skipped is not completed and must remain visible.

A topic may be Completed even if no MCQ test has been taken. A topic is MCQ-tested only when a formal test has been fully submitted and evaluated.

---

## 4. MCQ and assessment process map

### Formative practice
- Use one-question-at-a-time or five-question practice only when the student asks for that learning format.
- Evaluate each answer with a concise explanation when requested.
- Do not count formative questions as a formal test in `MCQ_HISTORY.csv`, unless a separate, explicitly designed record format is introduced.
- Do not infer topic completion from correct answers.

### Formal topic test
- Exactly 25 questions.
- Questions must come only from explicitly confirmed completed topics.
- Display all 25 together.
- Four options (A, B, C, D) per question.
- Keep the answer key hidden until the student submits all answers.
- One mark per correct answer; no negative marking unless requested.
- Wait for the complete response before final evaluation.

### Score bands

| Score | Classification |
|---:|---|
| 22–25 | Excellent |
| 18–21 | Very Good |
| 14–17 | Good, but needs revision |
| 10–13 | Needs Improvement |
| 0–9 | More preparation required |

Record weak topics only when the answer-level evidence supports the conclusion. Preserve test history; do not replace old scores.

---

## 5. Progress data and update protocol

### Canonical update sequence

1. Obtain explicit student confirmation for every topic state change.
2. Validate each topic ID against `syllabus/TOPIC_DATABASE.json`.
3. Create a unique update ID for a sync payload.
4. Append topic status events to `TOPIC_COMPLETION.csv`.
5. Append the real session to `DAILY_LOG.csv`.
6. If a formal test was evaluated, append its result to `MCQ_HISTORY.csv`.
7. Add revision and weak-topic records only when supported.
8. Append the processed update to `SYNC_EVENTS.jsonl`; reject duplicate update IDs.
9. Run unit tests, syllabus validation and progress validation.
10. Regenerate `progress/STUDY_DASHBOARD.md`, `currentstatus.md` and `prompts/CURRENT_STATUS.md`.
11. Verify generated files, Git commit, branch and Actions result.
12. Report what succeeded and what failed.

### Current implementation details

- `automation/progress_sync.py` validates update IDs, dates, topic IDs, duplicate topic updates, MCQ arithmetic and related fields. It appends progress events and triggers dashboard/status generation.
- `automation/sync_current_status.py` derives the latest topic state from `TOPIC_COMPLETION.csv` and regenerates both current-status markdown files.
- `automation/generate_dashboard.py` calls the dashboard validator/generator.
- `docs/PROGRESS_UPDATE_FORMAT.md` defines the current progress payload.
- `docs/openapi/chatgpt-progress-sync.openapi.json` defines the GitHub Contents API action contract.
- `docs/CHATGPT_GITHUB_SYNC.md` explains the authenticated inbox and Actions processing model.
- A successful GitHub Contents API response means the inbox file was created; it does **not** by itself prove that the workflow processed the record. Verify the Actions run and resulting commit.

### Never do these

- Do not update progress because a lesson or quiz was merely presented.
- Do not backdate a study event.
- Do not count archived test results in current-cycle accuracy.
- Do not overwrite append-only records to hide a discrepancy.
- Do not claim an update succeeded based only on a planned tool call or HTTP inbox creation.
- Do not commit secrets, PATs, tokens or private credentials.

---

## 6. System and repository status — 2026-12-18

This section describes the repository's recorded state at the last inspection. Refresh it after verified repository changes.

### Study status

| Metric | Recorded state |
|---|---:|
| Exam | TNPSC AHO — Diploma Standard, Code 432 |
| Units | 10 |
| Tracked topics | 131 |
| Completed topics | 0 |
| In-progress topics | 0 |
| Pending topics | 131 |
| Recorded overall completion | 0.00% |
| New-cycle formal MCQ tests | 0 |
| New-cycle MCQ questions | 0 |
| New-cycle cumulative accuracy | 0.00% |
| Next recorded topic | `U01-001` — Horticulture: definition, scope and importance |

The archived historical result of **22/25 (88%)** is preserved separately and excluded from the new-cycle metrics. Chat-based lesson and formative-quiz activity is not automatically represented in the GitHub progress ledger. The next topic remains U01-001 until the student explicitly confirms completion and the structured repository history is updated.

### Unit topic inventory

| Unit | Topic count |
|---|---:|
| U01 — Basic Horticulture and Plant Propagation | 21 |
| U02 — Soil and Fertility, Irrigation and Weed Management | 14 |
| U03 — Production Technology of Fruits and Vegetables | 17 |
| U04 — Production Technology of Flower Crops and Landscaping | 12 |
| U05 — Spices, Plantation, Medicinal and Aromatic Crops | 7 |
| U06 — Insect Pests and Diseases of Horticultural Crops | 12 |
| U07 — Post-Harvest Handling and Value Addition | 11 |
| U08 — Livestock Management and Poultry Production | 9 |
| U09 — Commercial Agriculture | 10 |
| U10 — Farm Management, Marketing and Extension Education | 18 |
| **Total** | **131** |

### Automation status

<**Known blocker — do not describe automatic sync as healthy until fixed and verified.**>

At the last inspection:
- The only repository branch returned by GitHub was `main`.
- `.github/workflows/progress-sync.yml` listens for progress pushes on `automation/full-preparation-system`.
- The workflow checks out and pushes to `automation/full-preparation-system`.
- The OpenAPI action schema restricts inbox writes to `automation/full-preparation-system`.
- `README.md` and `docs/CHATGPT_GITHUB_SYNC.md` also describe that feature branch.
- A previously inspected scheduled Actions run failed at checkout because the configured feature branch did not exist.

**Impact:** The scheduled workflow may start on the default branch, but its checkout still targets the missing feature branch. Push-triggered sync also depends on the missing branch. Therefore the end-to-end progress sync is currently **configured but blocked / not verified operational**.

**Required repair decision:** Align the workflow, API schema, README and sync documentation to one real target branch. For this single-user preparation repository, using `main` is the simplest option if direct automated progress commits to main are acceptable. Otherwise recreate and maintain the feature branch and ensure scheduled runs can check it out. Do not change the branch policy silently; test the selected design with a real health-check or harmless test payload, then verify the Actions run and resulting commit.

### Tests and verification

- A previous conversation reported that `python -m unittest discover -s tests -v` passed at that time.
- The latest scheduled workflow run inspected in the project context failed during checkout, before tests could run.
- Do not report the latest GitHub Actions run as passing until a fresh successful run is visible.
- After automation changes, run:
  `python -m unittest discover -s tests -v`
  `python automation/validate_syllabus.py`
  and the repository's progress/dashboard validation path.

### Repository structure changes

- PR #8 was reported merged into `main`.
- This `AGENT.md` addition is a documentation change and should be reviewed through a dedicated pull request.
- No study progress is changed by adding or editing this guide.

---

## 7. Command map for the student

| Student command | Agent behaviour |
|---|---|
| `Start Preparation` / `Let's start` | Read current status and teach the next pending topic |
| `What topics should I cover today?` | Give topic-wise coverage in official order; no hourly timetable |
| `Next Topic` | Move to the next pending topic after checking confirmation |
| `Detailed Notes` | Produce comprehensive notes for the current topic |
| `Explain Again` | Re-explain in simpler English |
| `More Examples` | Add relevant horticulture examples |
| `TNAU Reference` | Find and provide relevant authoritative references |
| `Practice` / `Topic Quiz` | Provide formative exercises or a requested short quiz |
| `Start MCQ` | Prepare the formal 25-question test from confirmed completed topics only |
| `Evaluate My Answers` | Evaluate the complete submitted answer set |
| `Mark Completed` | Ask/verify explicit confirmation, then update only confirmed topic(s) |
| `Show Status` | Display unit, topic, MCQ and revision status separately |
| `Show Roadmap` | Display all 10 units and topic states derived from progress records |
| `Update Status` | Validate history and regenerate status/dashboard |
| `Revise` / `Revision Test` | Revise completed topics only |
| `Weak Topics` | Show evidence-backed weak topics |
| `Skip Topic` | Ask for explicit confirmation; record as Skipped, never Completed |

If the student asks for a different practice format (for example, five MCQs one at a time), honour that request as formative practice while preserving the formal 25-question assessment rules.

---

## 8. Sources and authoritative references

- **Official TNPSC Code 432 syllabus:** https://www.tnpsc.gov.in/static_pdf/syllabus/HORTI_DIPLOMA_STD.pdf
- **TNAU Agritech:** https://agritech.tnau.ac.in/
- **ICAR:** https://icar.org.in/
- **Repository topic index:** `syllabus/TOPIC_DATABASE.json`
- **Detailed repository rules:** `prompts/MASTER_PROMPT.md` and `prompts/REPOSITORY_ANALYSIS_PROMPT.md`

The official TNPSC document controls syllabus scope. TNAU and other recognized technical references support teaching and answer accuracy; they do not replace the official syllabus.

---

## 9. Definition of done

A preparation topic is complete only when:
- The student explicitly confirms it was studied.
- Its exact topic ID and state are correctly recorded.
- The progress history validates.
- The generated status/dashboard reflect the event.

A formal MCQ test is complete only when:
- Exactly 25 questions were issued from confirmed completed topics.
- The student submitted the complete answer set.
- All answers were evaluated and explained.
- The test result and evidence-backed weak topics were recorded.

A repository automation change is complete only when:
- Workflow and API contract agree on the target branch.
- Tests and validators pass.
- A real workflow run succeeds.
- The expected records and generated files are committed.
- The resulting GitHub state is inspected and reported.

**Agent's final responsibility:** preserve the student's verified preparation history, teach the exact next syllabus topic, and clearly distinguish what is planned, what is recorded, and what has actually succeeded.
