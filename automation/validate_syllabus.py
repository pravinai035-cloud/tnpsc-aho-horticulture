#!/usr/bin/env python3
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from progress_tools import validate
errors,warnings,topics,latest=validate()
for x in warnings:print("WARNING:",x)
for x in errors:print("ERROR:",x)
if errors:raise SystemExit(1)
print("Validated Code 432: ten units, {} topic IDs.".format(len(topics)))
