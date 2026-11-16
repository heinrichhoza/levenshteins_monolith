from dao.db import get_jobs as get_db_jobs, save_job as save_db_job
from exceptions.http_base import BadRequestException
from models.lm import Job, Status
from util.infrastructure.response_list_modifiers import PageInfo

def get_next_job() -> Job:
  jobs = get_db_jobs(status=Status.REQUESTED, include_words=True, page_info=PageInfo(1, 1))
  if len(jobs) == 0:
    return None
  
  return jobs[0]

def get_jobs(status:Status = None, include_words:bool = False) -> list[Job]:
  grievances = []
  
  if status is not None and not isinstance(status, Status):
    grievances.append('a status must be a Status.')
  
  if not isinstance(include_words, bool):
    grievances.append('the "include words" flag must be a boolean.')
  
  if len(grievances) > 0:
    raise TypeError('\n'.join(grievances))
  
  return get_db_jobs(status, include_words)

def save_job(job:Job) -> Job:
  grievances = []
  
  if job.id is None:
    if job.phrase is None:
      grievances.append('a new job must have a phrase.')
    
    job.status = Status.REQUESTED
    job.calculation_runtime = None
    job.storage_runtime = None
    job.total_runtime = None
  
  if len(grievances) > 0:
    raise BadRequestException('\n'.join(grievances))
  
  return save_db_job(job)