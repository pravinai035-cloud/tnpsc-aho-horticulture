#!/usr/bin/env python3
"""Check the topic database structure and progress-record references."""
from progress_tools import validate, DB
errors, warnings, topics, rows = validate()
if not DB.get("source", "").startswith("https://www.tnpsc.gov.in/"):
    errors.append("Syllabus source must be an official TNPSC URL.")
if DB.get("syllabus_code") != "432":
    errors.append("Expected TNPSC syllabus code 432.")
if len(DB.get("units", [])) != 10:
    errors.append("Expected exactly ten syllabus units.")
for unit in DB.get("units", []):
    if not unit.get("topics"):
        errors.append(f'No topics listed for {unit.get("id")}')
for warning in warnings: print("WARNING:", warning)
for error in errors: print("ERROR:", error)
if errors: raise SystemExit(1)
print(f"Validated Code 432 database: {len(DB['units'])} units, {len(topics)} topic IDs.")
