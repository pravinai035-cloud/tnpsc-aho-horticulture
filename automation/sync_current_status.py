#!/usr/bin/env python3
import csv,json
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
def read(p):
 if not p.exists():return []
 with p.open(newline="",encoding="utf-8") as f:return list(csv.DictReader(f))
def generate(root=ROOT):
 db=json.loads((root/"syllabus/TOPIC_DATABASE.json").read_text(encoding="utf-8"));latest={}
 for r in read(root/"progress/TOPIC_COMPLETION.csv"):latest[r["topic_id"]]=r["status"]
 topics=[];units=[];done=0
 for u in db["units"]:
  ut=[]
  for i,name in enumerate(u["topics"],1):
   tid=u["id"]+"-"+str(i).zfill(3);state={"completed":"Completed","partial":"In Progress","pending":"Not Started","skipped":"Not Started"}.get(latest.get(tid,"pending"),"Not Started")
   ut.append((tid,name,state));topics.append((tid,u["id"],name,state));done+=state=="Completed"
  c=sum(x[2]=="Completed" for x in ut);p=sum(x[2]=="In Progress" for x in ut)
  units.append((u["id"],u["name"],"Completed" if c==len(ut) else "In Progress" if c or p else "Not Started",c,len(ut)))
 logs=read(root/"progress/DAILY_LOG.csv");mcqs=read(root/"progress/MCQ_HISTORY.csv");revs=read(root/"progress/REVISION_LOG.csv")
 total=len(topics);q=sum(int(x.get("question_count") or 0) for x in mcqs);correct=sum(int(x.get("correct") or 0) for x in mcqs)
 weak=set()
 for x in mcqs:weak.update(y for y in (x.get("weak_topic_ids") or "").split(";") if y)
 L=["# TNPSC AHO — Current Study Status","","Last updated: "+datetime.now(timezone.utc).isoformat(timespec="seconds")+" (UTC)","","## 1. Student preparation overview","","- Student name: Unknown","- Examination: TNPSC Assistant Horticultural Officer (AHO)","- Standard: Diploma Standard; Code 432","- Preparation day: Unknown","- Overall preparation: {:.2f}%".format(100*done/total if total else 0),"- Overall status: "+("Completed" if done==total else "In Progress" if done else "Not Started"),"","## 2. TNPSC Code 432 syllabus information","","- Official syllabus: https://www.tnpsc.gov.in/static_pdf/syllabus/HORTI_DIPLOMA_STD.pdf","- Official units: 10. Detailed authority is the TNPSC PDF; database is a tracking index.","","## 3. All 10 syllabus units","","| Unit | Title | Status | Completed / total |","|---|---|---|---:|"]
 for x in units:L.append("| {} | {} | {} | {}/{} |".format(*x))
 L += ["","## 4. Topic-wise completion status","","| Topic ID | Unit | Topic | Status |","|---|---|---|---|"]
 for x in topics:L.append("| {} | {} | {} | {} |".format(x[0],x[1],x[2].replace("|","/"),x[3]))
 for heading,state in [("5. Completed topics","Completed"),("6. Partially completed topics","In Progress"),("7. Pending topics","Not Started")]:
  L += ["","## "+heading,""]
  vals=[x for x in topics if x[3]==state];L += ["- {} — {}".format(x[0],x[2]) for x in vals] or ["- None recorded."]
 L += ["","## 8. Daily study log","","| Date | Session | Topic IDs | Activity | Notes |","|---|---|---|---|---|"]
 for x in logs:L.append("| {} | {} | {} | {} | {} |".format(x.get("date",""),x.get("session_id",x.get("day","Unknown")),x.get("topic_ids",""),x.get("activity",""),x.get("notes","").replace("|","/")))
 if not logs:L.append("| Unknown | Unknown | Unknown | No verified structured log | Unknown |")
 incorrect=sum(int(x.get("incorrect") or 0) for x in mcqs);unanswered=sum(int(x.get("unanswered") or 0) for x in mcqs)
 L += ["","## 9. MCQ performance summary","","- Tests: {}".format(len(mcqs)),"- Questions: {}".format(q),"- Correct: {}".format(correct),"- Incorrect: {}".format(incorrect),"- Unanswered: {}".format(unanswered),"- Cumulative accuracy: {:.2f}%".format(100*correct/q if q else 0)]
 for x in mcqs:L.append("- {}: {}/{} ({}%) — {}".format(x.get("test_id","Unknown"),x.get("correct","Unknown"),x.get("question_count","Unknown"),x.get("accuracy_percent","Unknown"),x.get("date","Unknown")))
 L += ["","## 10. Weak topics",""]
 if weak:L += ["- {} — {}".format(t,next((x[2] for x in topics if x[0]==t),"Unknown")) for t in sorted(weak)]
 else:L.append("- Unknown for legacy test: three incorrect question IDs were not retained; no weak topics inferred.")
 L += ["","## 11. Revision history","","| Date | Topic | Reason | Status | Update ID |","|---|---|---|---|---|"]
 for x in revs:L.append("| {} | {} | {} | {} | {} |".format(x.get("date",""),x.get("topic_id",""),x.get("reason",""),x.get("status",""),x.get("source_update_id","")))
 if not revs:L.append("| Unknown | Unknown | No verified revision events | Unknown | Unknown |")
 L += ["","## Verified legacy details preserved","","- Definition and origin of horticulture: previously recorded Completed.","- Scope and branches of horticulture: previously recorded Completed; the broader U01-002 division/classification topic remains In Progress pending reconciliation of its additional coverage.","- Nutrition/health completed: vitamin sources/functions; mineral sources/functions; dietary fibre/carbohydrates; protein/antioxidant sources.","- Nutrition/health pending: nutritional deficiency disorders; health benefits of horticultural crops; nutritional importance of individual crops; food and nutritional security.","- Historical MCQ: 22/25 (88%); one test; three incorrect question IDs and topic mapping: Unknown.","- Economic, industrial and environmental importance; importance in India and Tamil Nadu: previously pending.","- Next recorded starting point: Nutritional Deficiency Disorders.","","## Data integrity","","- Displayed states: Not Started, In Progress, Completed.","- Unit status is derived from all child topics; only Completed topics count toward overall percentage.","- Unknown information remains Unknown; partial topics do not count as complete.",""]
 text="\n".join(L);(root/"currentstatus.md").write_text(text,encoding="utf-8");(root/"prompts/CURRENT_STATUS.md").write_text(text,encoding="utf-8");return text
if __name__=="__main__":generate();print("Status files generated")
