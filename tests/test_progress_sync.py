import csv,json,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"automation"))
from progress_sync import validate,process,catalog
class SyncTests(unittest.TestCase):
 def setUp(self):
  self.temp=tempfile.TemporaryDirectory();self.root=Path(self.temp.name)
  for d in ("syllabus","progress","prompts"): (self.root/d).mkdir(parents=True,exist_ok=True)
  units=[{"id":"U01","name":"One","topics":["A","B"]},{"id":"U02","name":"Two","topics":["C"]}]+[{"id":"U{:02d}".format(i),"name":"Unit {}".format(i),"topics":["Topic {}".format(i)]} for i in range(3,11)]
  (self.root/"syllabus/TOPIC_DATABASE.json").write_text(json.dumps({"syllabus_code":"432","units":units}))
  (self.root/"progress/TOPIC_COMPLETION.csv").write_text("topic_id,unit_id,topic,status,confirmed_on,notes\n")
  (self.root/"progress/DAILY_LOG.csv").write_text("date,day,topic_ids,activity,student_confirmation,notes\n")
  (self.root/"progress/MCQ_HISTORY.csv").write_text("test_id,date,topic_ids,question_count,correct,incorrect,unanswered,score,accuracy_percent,weak_topic_ids,source_notes\n")
  (self.root/"progress/WEAK_TOPICS.md").write_text("# Weak Topics\n")
  (self.root/"progress/REVISION_LOG.csv").write_text("revision_id,date,topic_id,reason,status,source_update_id\n")
  self.payload={"update_id":"session-12345678","study_date":"2026-12-17","topic_updates":[{"topic_id":"U01-001","status":"Completed"}]}
 def tearDown(self):self.temp.cleanup()
 def test_healthcheck_does_not_create_study_record(self):
  out=process({"kind":"healthcheck","update_id":"healthcheck-123456"},self.root)
  self.assertEqual(out["status"],"healthcheck")
  self.assertNotIn("healthcheck",(self.root/"progress/TOPIC_COMPLETION.csv").read_text())
 def test_action_auth_and_api_failure_contract(self):
  spec=json.loads((Path(__file__).resolve().parents[1]/"docs/openapi/chatgpt-progress-sync.openapi.json").read_text())
  self.assertEqual(spec["components"]["securitySchemes"]["GitHubToken"]["scheme"],"bearer")
  op=spec["paths"][next(iter(spec["paths"]))]["put"]
  for code in ("201","401","403","409","422"):self.assertIn(code,op["responses"])
 def test_workflow_serializes_concurrent_runs(self):
  workflow=(Path(__file__).resolve().parents[1]/".github/workflows/progress-sync.yml").read_text()
  self.assertIn("group: aho-personal-chatgpt-progress-sync",workflow)
  self.assertIn("cancel-in-progress: false",workflow)
 def test_valid_update(self):
  self.assertEqual(process(self.payload,self.root)["status"],"success")
  self.assertTrue((self.root/"currentstatus.md").exists())
 def test_invalid_topic(self):
  p=dict(self.payload);p["topic_updates"]=[{"topic_id":"U99-001","status":"Completed"}]
  with self.assertRaisesRegex(ValueError,"Unknown topic_id"):validate(p,catalog(self.root)[1])
 def test_duplicate(self):
  process(self.payload,self.root);self.assertEqual(process(self.payload,self.root)["status"],"duplicate")
 def test_missing_fields(self):
  with self.assertRaisesRegex(ValueError,"study_date"):validate({"update_id":"session-12345678"},catalog(self.root)[1])
 def test_bad_mcq_arithmetic(self):
  p=dict(self.payload);p["mcq"]={"test_id":"t1","question_count":10,"correct":8,"incorrect":1,"unanswered":0}
  with self.assertRaisesRegex(ValueError,"question_count"):validate(p,catalog(self.root)[1])
 def test_valid_mcq_weakness_and_revision(self):
  p=dict(self.payload);p["mcq"]={"test_id":"t1","question_count":10,"correct":8,"incorrect":1,"unanswered":1,"score_percentage":80,"weak_topic_ids":["U01-001"]};p["weak_topic_ids"]=["U01-001"];p["revision_topic_ids"]=["U01-001"]
  process(p,self.root);self.assertIn("80.00",(self.root/"progress/MCQ_HISTORY.csv").read_text())
 def test_sequential_sessions_preserve_history(self):
  process(self.payload,self.root);p=dict(self.payload);p["update_id"]="session-87654321";p["topic_updates"]=[{"topic_id":"U01-002","status":"In Progress"}];process(p,self.root)
  self.assertEqual(len(list(csv.DictReader((self.root/"progress/DAILY_LOG.csv").open()))),2)
  self.assertIn("Sync ID: session-12345678",(self.root/"progress/DAILY_LOG.csv").read_text())
if __name__=="__main__":unittest.main()
