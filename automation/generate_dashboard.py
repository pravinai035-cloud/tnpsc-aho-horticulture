#!/usr/bin/env python3
from progress_tools import dashboard
errors, warnings = dashboard()
if errors:
    raise SystemExit("Cannot generate a trusted dashboard while validation errors exist.")
print("Generated progress/STUDY_DASHBOARD.md")
