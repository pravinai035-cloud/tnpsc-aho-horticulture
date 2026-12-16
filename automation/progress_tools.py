#!/usr/bin/env python3
"""Validate TNPSC AHO progress records and build a derived dashboard. Python stdlib only."""
from __future__ import annotations
import csv, json
from pathlib import Path
from datetime import date

ROOT = Path(__file__).resolve().parents[1]
DB = json.loads((ROOT / "syllabus/TOPIC_DATABASE.json").read_text(encoding="utf-8"))
STATUSES = {"completed", "partial", "pending", "skipped"}

def read_csv(path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))

def validate():
    errors, warnings = [], []
    known = {t["id"]: u["id"] for u in DB["units"] for t in []}
    # Topic IDs are generated from the canonical ordered topic list.
    all_topics = {}
    for unit in DB["units"]:
        for i, topic in enumerate(unit["topics"], 1):
            all_topics[f'{unit["id"]}-{i:03d}'] = (unit["id"], topic)
    completion = read_csv(ROOT / "progress/TOPIC_COMPLETION.csv")
    seen = set()
    for row in completion:
        tid = row.get("topic_id", "")
        if tid not in all_topics:
            errors.append(f"Unknown topic_id in TOPIC_COMPLETION.csv: {tid}")
        if row.get("status") not in STATUSES:
            errors.append(f"Invalid status for {tid}: {row.get('status')}")
        if tid in seen:
            warnings.append(f"Multiple status rows for {tid}; latest row wins in dashboard.")
        seen.add(tid)
    for row in read_csv(ROOT / "progress/MCQ_HISTORY.csv"):
        try:
            q, c, inc, un = [int(row.get(k) or 0) for k in ("question_count","correct","incorrect","unanswered")]
            if q != c + inc + un:
                errors.append(f'{row.get("test_id")}: question_count must equal correct+incorrect+unanswered')
            if c > q or inc > q or un > q:
                errors.append(f'{row.get("test_id")}: answer counts exceed question count')
        except ValueError:
            errors.append(f'{row.get("test_id")}: non-integer MCQ counts')
    return errors, warnings, all_topics, completion

def dashboard():
    errors, warnings, topics, rows = validate()
    latest = {}
    for row in rows:
        latest[row["topic_id"]] = row
    total = len(topics)
    counts = {s: 0 for s in STATUSES}
    units = []
    for unit in DB["units"]:
        unit_topics = [(tid, data) for tid, data in topics.items() if data[0] == unit["id"]]
        done = sum(1 for tid, _ in unit_topics if latest.get(tid, {}).get("status") == "completed")
        partial = sum(1 for tid, _ in unit_topics if latest.get(tid, {}).get("status") == "partial")
        skipped = sum(1 for tid, _ in unit_topics if latest.get(tid, {}).get("status") == "skipped")
        pending = len(unit_topics) - done - partial - skipped
        counts["completed"] += done; counts["partial"] += partial
        counts["skipped"] += skipped; counts["pending"] += pending
        units.append((unit["id"], unit["name"], done, partial, pending, skipped, len(unit_topics)))
    tests = read_csv(ROOT / "progress/MCQ_HISTORY.csv")
    valid_scores = []
    for t in tests:
        try:
            valid_scores.append((int(t["correct"]), int(t["question_count"])))
        except (ValueError, KeyError):
            pass
    correct = sum(c for c, _ in valid_scores); questions = sum(q for _, q in valid_scores)
    accuracy = (100 * correct / questions) if questions else 0
    lines = [
        "# TNPSC AHO Study Dashboard", "",
        f"> Generated: {date.today().isoformat()} | Syllabus: TNPSC Horticulture Diploma Standard, Code 432", "",
        "## Overall syllabus status", "",
        f"- Tracked syllabus topics: **{total}**",
        f"- Completed: **{counts['completed']}**",
        f"- Partially completed: **{counts['partial']}**",
        f"- Pending: **{counts['pending']}**",
        f"- Skipped (not counted as completed): **{counts['skipped']}**",
        f"- Confirmed completion: **{counts['completed'] / total * 100:.1f}%**", "",
        "## Unit-wise progress", "",
        "| Unit | Name | Completed | Partial | Pending | Skipped | Total |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for uid, name, done, part, pend, skip, n in units:
        lines.append(f"| {uid} | {name} | {done} | {part} | {pend} | {skip} | {n} |")
    lines += ["", "## MCQ performance", "",
              f"- Recorded tests: **{len(tests)}**",
              f"- Questions across recorded tests: **{questions}**",
              f"- Correct answers: **{correct}**",
              f"- Cumulative accuracy (question-weighted): **{accuracy:.1f}%**", "",
              "Legacy test records may contain aggregate scores only; do not infer question-level weaknesses.", "",
              "## Validation", "",
              f"- Errors: **{len(errors)}**", f"- Warnings: **{len(warnings)}**"]
    for e in errors: lines.append(f"- ERROR: {e}")
    for w in warnings: lines.append(f"- WARNING: {w}")
    lines += ["", "## Next topic", ""]
    next_item = next(((tid, data) for tid, data in topics.items()
                      if latest.get(tid, {}).get("status", "pending") in ("pending", "partial")), None)
    if next_item:
        tid, (uid, name) = next_item
        lines.append(f"- Earliest not fully completed topic: **{tid} — {name}** ({uid}).")
    else:
        lines.append("- No pending or partial topics recorded.")
    lines += ["", "_This dashboard is derived from append-only progress records. A skipped topic is never treated as completed._", ""]
    (ROOT / "progress/STUDY_DASHBOARD.md").write_text("\n".join(lines), encoding="utf-8")
    return errors, warnings

if __name__ == "__main__":
    errs, warns = dashboard()
    for w in warns: print("WARNING:", w)
    for e in errs: print("ERROR:", e)
    if errs: raise SystemExit(1)
    print("Dashboard generated; records validated.")
