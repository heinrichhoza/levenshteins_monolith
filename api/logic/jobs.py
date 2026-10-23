from dao.db import save_job as save_db_job
from exceptions.http_base import BadRequestException
from models.lm import Job, Status
from util.infrastructure.response_list_modifiers import PageInfo, default_page_info

def get_jobs(page_info:PageInfo = default_page_info) -> list[Job]:
  raise NotImplementedError()

def post_job(job:Job) -> Job:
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