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
