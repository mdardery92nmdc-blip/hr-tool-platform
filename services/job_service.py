from collections import OrderedDict
from copy import deepcopy
from datetime import datetime,timezone
from threading import Lock
from typing import Any
jobs: OrderedDict[str,dict[str,Any]]=OrderedDict(); lock=Lock(); MAX_JOBS=500
def now(): return datetime.now(timezone.utc).isoformat()
def create_job(job_id: str):
    with lock:
        jobs[job_id]={'job_id':job_id,'status':'queued','sent':0,'failed':0,'skipped':0,'message':'Queued','updated_at':now()}
        while len(jobs)>MAX_JOBS: jobs.popitem(last=False)
def update_job(job_id: str, **values):
    with lock:
        if job_id not in jobs: return
        jobs[job_id].update(values); jobs[job_id]['updated_at']=now(); jobs.move_to_end(job_id)
def get_job(job_id: str):
    with lock:
        value=jobs.get(job_id); return deepcopy(value) if value else None
