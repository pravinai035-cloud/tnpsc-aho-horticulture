import csv
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "automation"))
from personal_chatgpt_sync import process


class PersonalChatGPTSyncTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        for folder in ("syllabus", "progress", "prompts"):
            (self.root / folder).mkdir(parents=True, exist_ok=True)
        units = [{"id": f"U{i:02d}", "name": f"Unit {i}", "topics": [f"Topic {i}"]} for i in range(1, 11)]
        (self.root / "syllabus/TOPIC_DATABASE.json").write_text(
            json.dumps({"syllabus_code": "432", "units": units}), encoding="utf-8"
        )
        (self.root / "prompts/CURRENT_STATUS.md").write_text(
            "# Current Status\nTNPSC Code 432\n", encoding="utf-8"
        )
        (self.root / "progress/TOPIC_COMPLETION.csv").write_text(
            "topic_id,unit_id,topic,status,confirmed_on,notes\n", encoding="utf-8"
        )
        (self.root / "progress/DAILY_LOG.csv").write_text(
            "date,day,topic_ids,activity,student_confirmation,notes\n", encoding="utf-8"
        )
        (self.root / "progress/MCQ_HISTORY.csv").write_text(
            "test_id,date,topic_ids,question_count,correct,incorrect,unanswered,score,accuracy_percent,weak_topic_ids,source_notes\n",
            encoding="utf-8",
        )
        (self.root / "progress/REVISION_LOG.csv").write_text(
            "revision_id,date,topic_id,reason,status,source_update_id\n", encoding="utf-8"
        )
        (self.root / "progress/WEAK_TOPICS.md").write_text("# Weak Topics\n", encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def test_healthcheck_is_not_a_study_record(self):
        before = (self.root / "progress/TOPIC_COMPLETION.csv").read_text()
        result = process({"kind": "healthcheck", "update_id": "healthcheck-20261217"}, self.root)
        self.assertEqual(result["status"], "healthcheck")
        self.assertTrue(result["current_status_read"])
        self.assertFalse(result["progress_changed"])
        self.assertEqual(before, (self.root / "progress/TOPIC_COMPLETION.csv").read_text())
        self.assertFalse((self.root / "progress/SYNC_EVENTS.jsonl").exists())

    def test_requires_explicit_student_confirmation(self):
        payload = {
            "update_id": "session-20261217-001",
            "study_date": "2026-12-17",
            "topic_updates": [{"topic_id": "U01-001", "status": "In Progress"}],
            "confirmation_summary": "Student confirmed partial study.",
        }
        with self.assertRaisesRegex(ValueError, "student_confirmation=true"):
            process(payload, self.root)

    def test_completed_topic_requires_topic_level_confirmation(self):
        payload = {
            "update_id": "session-20261217-002",
            "study_date": "2026-12-17",
            "student_confirmation": True,
            "confirmation_summary": "Student explicitly confirmed completion.",
            "topic_updates": [{"topic_id": "U01-001", "status": "Completed"}],
        }
        with self.assertRaisesRegex(ValueError, "completion_confirmed=true"):
            process(payload, self.root)


    def test_mcq_question_level_answers_are_persisted_and_checked(self):
        payload = {
            "update_id": "session-20261217-mcq",
            "study_date": "2026-12-17",
            "student_confirmation": True,
            "confirmation_summary": "Student approved recording of evaluated MCQ answers.",
            "topic_updates": [{"topic_id": "U01-001", "status": "In Progress"}],
            "mcq": {
                "test_id": "test-20261217-mcq",
                "question_count": 2,
                "correct": 1,
                "incorrect": 1,
                "unanswered": 0,
                "answers": [
                    {"question_no": 1, "topic_id": "U01-001", "question_text": "Question one?", "selected_answer": "A", "correct_answer": "A"},
                    {"question_no": 2, "topic_id": "U01-001", "question_text": "Question two?", "selected_answer": "B", "correct_answer": "C"}
                ]
            }
        }
        result = process(payload, self.root)
        self.assertEqual(result["status"], "success")
        rows = list(csv.DictReader((self.root / "progress/MCQ_ANSWERS.csv").open(encoding="utf-8")))
        self.assertEqual([row["result"] for row in rows], ["Correct", "Incorrect"])

    def test_mcq_aggregate_must_match_answer_details(self):
        payload = {
            "update_id": "session-20261217-mcqbad",
            "study_date": "2026-12-17",
            "student_confirmation": True,
            "confirmation_summary": "Student approved the test record.",
            "topic_updates": [{"topic_id": "U01-001", "status": "In Progress"}],
            "mcq": {
                "test_id": "test-20261217-mcqbad",
                "question_count": 1,
                "correct": 1,
                "incorrect": 0,
                "unanswered": 0,
                "answers": [
                    {"question_no": 1, "topic_id": "U01-001", "question_text": "Question?", "selected_answer": "B", "correct_answer": "A"}
                ]
            }
        }
        with self.assertRaisesRegex(ValueError, "aggregate counts"):
            process(payload, self.root)

    def test_confirmed_update_writes_log_and_status(self):
        payload = {
            "update_id": "session-20261217-003",
            "study_date": "2026-12-17",
            "student_confirmation": True,
            "confirmation_summary": "Student explicitly confirmed completion of Topic 1.",
            "topic_updates": [{
                "topic_id": "U01-001",
                "status": "Completed",
                "completion_confirmed": True,
            }],
        }
        result = process(payload, self.root)
        self.assertEqual(result["status"], "success")
        self.assertTrue((self.root / "prompts/CURRENT_STATUS.md").exists())
        self.assertIn("10.00%", (self.root / "prompts/CURRENT_STATUS.md").read_text())
        daily = list(csv.DictReader((self.root / "progress/DAILY_LOG.csv").open(encoding="utf-8")))
        self.assertEqual(len(daily), 1)
        self.assertEqual(daily[0]["topic_ids"], "U01-001")


if __name__ == "__main__":
    unittest.main()
