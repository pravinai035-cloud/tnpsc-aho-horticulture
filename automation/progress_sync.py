#!/usr/bin/env python3
import csv,json,re,sys
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parents[1]
ST={"Not Started":"pending","In Progress":"partial","Completed":"completed"}
def read_csv(p):
 with p.open(newline="",encoding="utf-8") as f:return list(csv.DictReader(f))
def write_csv(p,rows,fields):
 with p.open("w",newline="",encoding="utf-8") as f:
  w=csv.DictWriter(f,fieldnames=fields);w.writeheader();w.writerows(rows)
def catalog(root):
 db=json.loads((root/"syllabus/TOPIC_DATABASE.json").read_text(encoding="utf-8"))
 return db,{u["id"]+"-"+str(i).zfill(3):(u["id"],name) for u in db["units"] for i,name in enumerate(u["topics"],1)}
def validate(p,topics):
 if not isinstance(p,dict):raise ValueError("Payload must be an object")
 uid=p.get("update_id","")
 if not isinstance(uid,str) or not re.fullmatch(r"[A-Za-z0-9_-]{8,80}",uid):raise ValueError("Invalid update_id")
 try:datetime.strptime(p.get("study_date",""),"%Y-%m-%d")
 except (TypeError,ValueError):raise ValueError("study_date must be YYYY-MM-DD")
 ups=p.get("topic_updates")
 if not isinstance(ups,list) or not ups:raise ValueError("topic_updates must be non-empty")
 seen=set()
 for x in ups:
  if not isinstance(x,dict) or x.get("topic_id") not in topics:raise ValueError("Unknown topic_id")
  if x["topic_id"] in seen:raise ValueError("Duplicate topic_id")
  seen.add(x["topic_id"])
  if x.get("status") not in ST:raise ValueError("Status must be Not Started, In Progress or Completed")
 dur=p.get("duration_minutes")
 if dur is not None and (type(dur)!=int or not 0<=dur<=1440):raise ValueError("duration_minutes must be 0..1440")
 for key in ("weak_topic_ids","revision_topic_ids"):
  if not isinstance(p.get(key,[]),list) or any(x not in topics for x in p.get(key,[])):raise ValueError("Invalid "+key)
 m=p.get("mcq")
 if m is not None:
  if not isinstance(m,dict) or any(k not in m for k in ("test_id","question_count","correct","incorrect","unanswered")):raise ValueError("MCQ fields missing")
  vals=[m[k] for k in ("question_count","correct","incorrect","unanswered")]
  if any(type(x)!=int or x<0 for x in vals):raise ValueError("MCQ counts must be non-negative integers")
  q,c,i,u=vals
  if q<1 or q!=c+i+u:raise ValueError("MCQ question_count must equal correct+incorrect+unanswered")
  pct=round(c*100/q,2)
  if "score_percentage" in m and abs(float(m["score_percentage"])-pct)>0.01:raise ValueError("MCQ score_percentage mismatch")
  if any(x not in topics for x in m.get("weak_topic_ids",[])):raise ValueError("Unknown MCQ weak topic")
 if not isinstance(p.get("summary",""),str) or len(p.get("summary",""))>2000:raise ValueError("summary max length is 2000")
def process(p,root=ROOT):
 if isinstance(p,dict) and p.get("kind")=="healthcheck":
  uid=p.get("update_id","")
  if not isinstance(uid,str) or not re.fullmatch(r"[A-Za-z0-9_-]{8,80}",uid):raise ValueError("Invalid healthcheck update_id")
  return {"status":"healthcheck","update_id":uid,"progress_changed":False}
 db,topics=catalog(root);validate(p,topics)
 ev=root/"progress/SYNC_EVENTS.jsonl"
 old=[json.loads(x) for x in ev.read_text(encoding="utf-8").splitlines() if x.strip()] if ev.exists() else []
 if any(x.get("update_id")==p["update_id"] for x in old):return {"status":"duplicate","update_id":p["update_id"]}
 m=p.get("mcq")
 if m:
  if not isinstance(m.get("test_id"),str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,80}",m["test_id"]):raise ValueError("Invalid MCQ test_id")
  mp=root/"progress/MCQ_HISTORY.csv";existing_mcq=read_csv(mp)
  if any(r.get("test_id")==m["test_id"] for r in existing_mcq):raise ValueError("Duplicate MCQ test_id")
  if any(t not in topics for t in m.get("topic_ids",[])):raise ValueError("Unknown MCQ topic_id")
 cp=root/"progress/TOPIC_COMPLETION.csv";rows=read_csv(cp);fields=list(rows[0]) if rows else ["topic_id","unit_id","topic","status","confirmed_on","notes"]
 for x in p["topic_updates"]:
  unit,name=topics[x["topic_id"]]
  rows.append({"topic_id":x["topic_id"],"unit_id":unit,"topic":name,"status":ST[x["status"]],"confirmed_on":p["study_date"],"notes":"ChatGPT sync "+p["update_id"]+"; "+p.get("summary","")})
 write_csv(cp,rows,fields)
 dp=root/"progress/DAILY_LOG.csv";dr=read_csv(dp);df=list(dr[0]) if dr else ["date","session_id","topic_ids","activity","student_confirmation","notes"]
 entry={"date":p["study_date"],"topic_ids":";".join(x["topic_id"] for x in p["topic_updates"]),"activity":"ChatGPT study session","student_confirmation":"Explicitly confirmed","notes":"Sync ID: "+p["update_id"]+"; "+p.get("summary","")+(( " Duration: "+str(p["duration_minutes"])+" minutes.") if p.get("duration_minutes") is not None else "")}
 if "session_id" in df:entry["session_id"]=p["update_id"]
 if "day" in df:entry["day"]=p.get("study_day","Unknown")
 dr.append({k:v for k,v in entry.items() if k in df})
 write_csv(dp,dr,df)
 m=p.get("mcq")
 if m:
  mp=root/"progress/MCQ_HISTORY.csv";mr=read_csv(mp);mf=list(mr[0]) if mr else ["test_id","date","topic_ids","question_count","correct","incorrect","unanswered","score","accuracy_percent","weak_topic_ids","source_notes"]
  if any(r.get("test_id")==m["test_id"] for r in mr):raise ValueError("Duplicate MCQ test_id")
  mr.append({"test_id":m["test_id"],"date":p["study_date"],"topic_ids":";".join(m.get("topic_ids",[x["topic_id"] for x in p["topic_updates"]])),"question_count":m["question_count"],"correct":m["correct"],"incorrect":m["incorrect"],"unanswered":m["unanswered"],"score":m["correct"],"accuracy_percent":"{:.2f}".format(m["correct"]*100/m["question_count"]),"weak_topic_ids":";".join(m.get("weak_topic_ids",p.get("weak_topic_ids",[]))),"source_notes":"ChatGPT sync "+p["update_id"]})
  write_csv(mp,mr,mf)
 if p.get("weak_topic_ids"):
  wp=root/"progress/WEAK_TOPICS.md";txt=wp.read_text(encoding="utf-8") if wp.exists() else "# Weak Topics\n"
  txt+="\n\n## Confirmed session "+p["study_date"]+"\n"+"\n".join("- "+t+" — "+topics[t][1] for t in p["weak_topic_ids"])+"\n";wp.write_text(txt,encoding="utf-8")
 if p.get("revision_topic_ids"):
  rp=root/"progress/REVISION_LOG.csv";rr=read_csv(rp) if rp.exists() else [];rf=list(rr[0]) if rr else ["revision_id","date","topic_id","reason","status","source_update_id"]
  for tid in p["revision_topic_ids"]:
   rid=p["update_id"]+"-"+tid
   if not any(x.get("revision_id")==rid for x in rr):rr.append({"revision_id":rid,"date":p["study_date"],"topic_id":tid,"reason":"Revision requested","status":"Pending","source_update_id":p["update_id"]})
  write_csv(rp,rr,rf)
 with ev.open("a",encoding="utf-8") as f:f.write(json.dumps({"update_id":p["update_id"],"study_date":p["study_date"],"processed_at":datetime.now(timezone.utc).isoformat()},sort_keys=True)+"\n")
 from progress_tools import dashboard
 errors,warnings=dashboard(root=root)
 if errors:raise ValueError("Progress validation failed: "+"; ".join(errors))
 from sync_current_status import generate
 generate(root=root)
 return {"status":"success","update_id":p["update_id"],"topics_updated":len(p["topic_updates"]),"mcq_recorded":bool(m)}
if __name__=="__main__":
 payload=json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"));print(json.dumps(process(payload)))
