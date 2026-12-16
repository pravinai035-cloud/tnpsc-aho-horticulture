#!/usr/bin/env python3
"""Validate canonical Code 432 progress records and generate a derived dashboard."""
import csv,json
from pathlib import Path
from datetime import date
ROOT=Path(__file__).resolve().parents[1]
STATUSES={"completed","partial","pending","skipped"}
def read_csv(path):
 with path.open(newline="",encoding="utf-8") as f:return list(csv.DictReader(f))
def validate(root=ROOT):
 db=json.loads((root/"syllabus/TOPIC_DATABASE.json").read_text(encoding="utf-8"))
 topics={u["id"]+"-"+str(i).zfill(3):(u["id"],name) for u in db["units"] for i,name in enumerate(u["topics"],1)}
 errors=[];warnings=[];latest={}
 for r in read_csv(root/"progress/TOPIC_COMPLETION.csv"):
  tid=r.get("topic_id","")
  if tid not in topics:errors.append("Unknown topic_id: "+tid)
  if r.get("status") not in STATUSES:errors.append("Invalid status: "+tid)
  if tid in latest:warnings.append("Multiple history rows for "+tid+"; latest wins.")
  latest[tid]=r
 mcq_test_ids=set()
 for r in read_csv(root/"progress/MCQ_HISTORY.csv"):
  test_id=r.get("test_id","")
  if not test_id or test_id in mcq_test_ids:errors.append("Missing or duplicate MCQ test_id: "+test_id)
  mcq_test_ids.add(test_id)
  for tid in (r.get("topic_ids") or "").split(";"):
   if tid and tid not in topics:errors.append("Unknown MCQ topic_id: "+tid)
  for tid in (r.get("weak_topic_ids") or "").split(";"):
   if tid and tid not in topics:errors.append("Unknown weak topic_id: "+tid)
  try:
   q,c,i,u=[int(r.get(k) or 0) for k in ("question_count","correct","incorrect","unanswered")]
   if q!=c+i+u or q<1 or min(c,i,u)<0:errors.append("Invalid MCQ counts: "+r.get("test_id",""))
   if r.get("accuracy_percent"):
    if abs(float(r["accuracy_percent"])-100*c/q)>0.02:errors.append("Incorrect MCQ percentage: "+r.get("test_id",""))
  except (ValueError,ZeroDivisionError):errors.append("Non-numeric MCQ values: "+r.get("test_id",""))
 answer_path=root/"progress/MCQ_ANSWERS.csv"
 if answer_path.exists():
  answer_rows=read_csv(answer_path);groups={}
  for r in answer_rows:
   tid=r.get("topic_id","")
   if tid not in topics:errors.append("Unknown MCQ answer topic_id: "+tid)
   if r.get("result") not in ("Correct","Incorrect","Unanswered"):errors.append("Invalid MCQ answer result: "+r.get("test_id",""))
   selected=r.get("selected_answer","");answer=r.get("correct_answer","")
   expected="Unanswered" if not selected else "Correct" if selected==answer else "Incorrect"
   if selected not in ("","A","B","C","D") or answer not in ("A","B","C","D") or r.get("result")!=expected:
    errors.append("MCQ answer result does not match selected/correct answer: "+r.get("test_id",""))
   key=r.get("test_id","");g=groups.setdefault(key,{"correct":0,"incorrect":0,"unanswered":0,"numbers":set()})
   try:number=int(r.get("question_no","0"))
   except ValueError:number=0
   if number<1 or number in g["numbers"]:errors.append("Duplicate/invalid MCQ question number: "+key)
   g["numbers"].add(number)
   g[expected.lower()]+=1
  history={r.get("test_id",""):r for r in read_csv(root/"progress/MCQ_HISTORY.csv")}
  for key,g in groups.items():
   h=history.get(key)
   if not h:errors.append("MCQ answer rows have no history record: "+key);continue
   try:counts=(int(h["correct"]),int(h["incorrect"]),int(h["unanswered"]))
   except (ValueError,KeyError):errors.append("MCQ history counts invalid for answer rows: "+key);continue
   if counts!=(g["correct"],g["incorrect"],g["unanswered"]) or int(h["question_count"])!=len(g["numbers"]):
    errors.append("MCQ answer rows do not reconcile with history: "+key)
 for r in read_csv(root/"progress/DAILY_LOG.csv"):
  for tid in (r.get("topic_ids") or "").split(";"):
   if tid and tid not in topics:errors.append("Unknown daily-log topic_id: "+tid)
  if r.get("student_confirmation") and r.get("student_confirmation")!="Explicitly confirmed":
   errors.append("Daily log confirmation marker invalid: "+r.get("date",""))
  if r.get("date") and r.get("date")!="legacy-record":
   try:date.fromisoformat(r["date"])
   except ValueError:errors.append("Invalid daily-log date: "+r.get("date",""))
 revision_ids=set()
 for r in read_csv(root/"progress/REVISION_LOG.csv"):
  rid=r.get("revision_id","")
  if not rid or rid in revision_ids:errors.append("Missing or duplicate revision_id: "+rid)
  revision_ids.add(rid)
  if r.get("topic_id") not in topics:errors.append("Unknown revision topic_id: "+r.get("topic_id",""))
 event_path=root/"progress/SYNC_EVENTS.jsonl"
 if event_path.exists():
  event_ids=set()
  for line in event_path.read_text(encoding="utf-8").splitlines():
   if not line.strip():continue
   try:event=json.loads(line);uid=event.get("update_id","")
   except (ValueError,AttributeError):errors.append("Malformed sync event record.");continue
   if not uid or uid in event_ids:errors.append("Missing or duplicate sync update_id: "+uid)
   event_ids.add(uid)
 if db.get("syllabus_code")!="432" or len(db.get("units",[]))!=10:errors.append("Expected ten units for Code 432.")
 return errors,warnings,topics,latest
def dashboard(root=ROOT):
 errors,warnings,topics,latest=validate(root)
 total=len(topics);counts={s:0 for s in STATUSES};units=[]
 for u in json.loads((root/"syllabus/TOPIC_DATABASE.json").read_text(encoding="utf-8"))["units"]:
  ts=[(tid,latest.get(tid,{}).get("status","pending")) for tid,(uid,n) in topics.items() if uid==u["id"]]
  for tid,s in ts:counts[s]+=1
  units.append((u["id"],u["name"],sum(s=="completed" for _,s in ts),sum(s=="partial" for _,s in ts),sum(s=="pending" for _,s in ts),sum(s=="skipped" for _,s in ts),len(ts)))
 tests=read_csv(root/"progress/MCQ_HISTORY.csv");q=sum(int(x.get("question_count") or 0) for x in tests);c=sum(int(x.get("correct") or 0) for x in tests)
 lines=["# TNPSC AHO Study Dashboard","","> Generated: "+date.today().isoformat()+" | TNPSC Code 432","","## Overall syllabus status","", "- Tracked topics: "+str(total),"- Completed: "+str(counts["completed"]),"- In Progress: "+str(counts["partial"]),"- Not Started: "+str(counts["pending"]),"- Skipped (not counted complete): "+str(counts["skipped"]),"- Overall completion: {:.2f}%".format(100*counts["completed"]/total if total else 0),"","## Unit progress","","| Unit | Name | Completed | In Progress | Not Started | Skipped | Total |","|---|---|---:|---:|---:|---:|---:|"]
 for x in units:lines.append("| {} | {} | {} | {} | {} | {} | {} |".format(*x))
 lines += ["","## MCQ performance","","- Tests: "+str(len(tests)),"- Questions: "+str(q),"- Correct: "+str(c),"- Cumulative accuracy: {:.2f}%".format(100*c/q if q else 0),"","Historical aggregate scores do not identify weak topics.","","## Validation","","- Errors: "+str(len(errors)),"- Warnings: "+str(len(warnings))]
 lines += ["- ERROR: "+x for x in errors]+["- WARNING: "+x for x in warnings]+[""]
 (root/"progress/STUDY_DASHBOARD.md").write_text("\n".join(lines),encoding="utf-8")
 return errors,warnings
if __name__=="__main__":
 e,w=dashboard()
 for x in w:print("WARNING:",x)
 for x in e:print("ERROR:",x)
 if e:raise SystemExit(1)
 print("Dashboard generated; records validated.")
