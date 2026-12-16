import csv, json, sys, unittest
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"automation"))
from progress_tools import validate
from sync_current_status import generate

class ResetBaselineTests(unittest.TestCase):
    def test_all_131_topics_start_pending(self):
        db=json.loads((ROOT/"syllabus/TOPIC_DATABASE.json").read_text(encoding="utf-8"))
        rows=list(csv.DictReader((ROOT/"progress/TOPIC_COMPLETION.csv").open(encoding="utf-8",newline="")))
        expected=sum(len(u["topics"]) for u in db["units"])
        self.assertEqual(len(db["units"]),10)
        self.assertEqual(expected,131)
        self.assertEqual(len(rows),131)
        self.assertEqual(len({r["topic_id"] for r in rows}),131)
        self.assertTrue(all(r["status"]=="pending" for r in rows))
        self.assertTrue(all(not r["confirmed_on"] for r in rows))

    def test_historical_mcq_is_archived_not_active(self):
        active=list(csv.DictReader((ROOT/"progress/MCQ_HISTORY.csv").open(encoding="utf-8",newline="")))
        archived=list(csv.DictReader((ROOT/"archive/2026-12-17-pre-reset/MCQ_HISTORY.csv").open(encoding="utf-8",newline="")))
        self.assertEqual(active,[])
        self.assertEqual(len(archived),1)
        self.assertEqual(archived[0]["test_id"],"LEGACY-001")
        self.assertEqual(archived[0]["correct"],"22")

    def test_validation_and_generated_status(self):
        errors,warnings,topics,latest=validate(ROOT)
        self.assertEqual(errors,[])
        self.assertEqual(len(topics),131)
        generate(ROOT)
        current=(ROOT/"currentstatus.md").read_text(encoding="utf-8")
        dashboard=(ROOT/"progress/STUDY_DASHBOARD.md").read_text(encoding="utf-8")
        self.assertIn("- Overall preparation: 0.00%",current)
        self.assertIn("- Tests: 0",current)
        self.assertIn("None confirmed for the new preparation cycle",current)
        self.assertIn("Historical MCQ tests: 25 questions; 22 correct; archived accuracy: 88.00%",current)
        self.assertIn("- Completed: 0",dashboard)
        self.assertIn("- Not Started: 131",dashboard)
        self.assertIn("excluded from new-cycle metrics",dashboard)

if __name__=="__main__": unittest.main()
