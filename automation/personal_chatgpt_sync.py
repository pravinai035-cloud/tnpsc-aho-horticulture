#!/usr/bin/env python3
"""Confirmation-gated entry point for personal ChatGPT study updates.

The caller must obtain explicit student confirmation before submitting a study
payload. A healthcheck is deliberately non-mutating and is used for integration
tests; it never creates a study event or changes completion.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STATUS_PATH = ROOT / "prompts" / "CURRENT_STATUS.md"


def load_current_status():
    # Mandatory read-before-write guard. Status is a snapshot; canonical
    # topic history remains progress/TOPIC_COMPLETION.csv.
    if not STATUS_PATH.is_file():
        raise ValueError("prompts/CURRENT_STATUS.md is missing; refusing update")
    text = STATUS_PATH.read_text(encoding="utf-8")
    if "Code 432" not in text:
        raise ValueError("CURRENT_STATUS is not the expected Code 432 status")
    return text


def validate_mcq_answers(payload, root):
    mcq = payload.get("mcq")
    if mcq is None:
        return []
    answers = mcq.get("answers")
    if not isinstance(answers, list) or len(answers) != mcq.get("question_count"):
        raise ValueError("MCQ requires one answer record per question")
    rows = []
    seen = set()
    correct = incorrect = unanswered = 0
    for item in answers:
        number = item.get("question_no")
        topic_id = item.get("topic_id")
        selected = item.get("selected_answer", "")
        answer = item.get("correct_answer")
        question = item.get("question_text")
        if type(number) is not int or number < 1 or number > len(answers) or number in seen:
            raise ValueError("MCQ question_no values must be unique and sequential")
        seen.add(number)
        if not isinstance(topic_id, str) or not re.fullmatch(r"U(?:0[1-9]|10)-[0-9]{3}", topic_id):
            raise ValueError("Each MCQ answer requires a Code 432 topic_id")
        if not isinstance(question, str) or not question.strip():
            raise ValueError("Each MCQ answer requires question_text")
        if answer not in ("A", "B", "C", "D") or selected not in ("", "A", "B", "C", "D"):
            raise ValueError("MCQ answers must be A-D; use empty selected_answer for unanswered")
        result = "Unanswered" if not selected else "Correct" if selected == answer else "Incorrect"
        correct += result == "Correct"
        incorrect += result == "Incorrect"
        unanswered += result == "Unanswered"
        rows.append({
            "update_id": payload["update_id"],
            "test_id": mcq["test_id"],
            "date": payload["study_date"],
            "question_no": number,
            "topic_id": topic_id,
            "question_text": question.strip().replace("\\n", " "),
            "selected_answer": selected,
            "correct_answer": answer,
            "result": result,
        })
    if seen != set(range(1, len(answers) + 1)):
        raise ValueError("MCQ question_no values must cover 1..question_count")
    if (correct, incorrect, unanswered) != (
        mcq.get("correct"), mcq.get("incorrect"), mcq.get("unanswered")
    ):
        raise ValueError("MCQ aggregate counts do not match question-level answers")
    return rows


def append_mcq_answers(rows, root):
    if not rows:
        return
    path = root / "progress" / "MCQ_ANSWERS.csv"
    fields = ["update_id", "test_id", "date", "question_no", "topic_id",
              "question_text", "selected_answer", "correct_answer", "result"]
    existing = []
    if path.exists():
        import csv
        with path.open(newline="", encoding="utf-8") as stream:
            existing = list(csv.DictReader(stream))
    if any(row.get("test_id") == rows[0]["test_id"] for row in existing):
        raise ValueError("Duplicate MCQ answer test_id")
    import csv
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(existing + rows)


def validate_confirmation(payload):
    if payload.get("kind") == "healthcheck":
        if not re.fullmatch(r"[A-Za-z0-9_-]{8,80}", payload.get("update_id", "")):
            raise ValueError("Invalid healthcheck update_id")
        return
    if payload.get("student_confirmation") is not True:
        raise ValueError("Explicit student_confirmation=true is required")
    if not isinstance(payload.get("confirmation_summary"), str) or not payload["confirmation_summary"].strip():
        raise ValueError("confirmation_summary must record what the student confirmed")
    updates = payload.get("topic_updates")
    if not isinstance(updates, list) or not updates:
        raise ValueError("topic_updates must be non-empty")
    for item in updates:
        if item.get("status") not in ("In Progress", "Completed"):
            raise ValueError("Study updates must be In Progress or Completed")
        if item["status"] == "Completed" and item.get("completion_confirmed") is not True:
            raise ValueError("Each Completed topic requires completion_confirmed=true")


def process(payload, root=ROOT):
    # Read the latest status on every invocation, including healthchecks.
    status_text = (root / "prompts" / "CURRENT_STATUS.md").read_text(encoding="utf-8")
    if "Code 432" not in status_text:
        raise ValueError("CURRENT_STATUS is not the expected Code 432 status")
    validate_confirmation(payload)
    if payload.get("kind") == "healthcheck":
        return {
            "status": "healthcheck",
            "update_id": payload["update_id"],
            "current_status_read": True,
            "progress_changed": False,
        }
    sys.path.insert(0, str(root / "automation"))
    from progress_sync import process as apply_confirmed_update
    return apply_confirmed_update(payload, root=root)


if __name__ == "__main__":
    payload = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    print(json.dumps(process(payload), sort_keys=True))
