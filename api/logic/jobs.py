from dao.db import \
  get_jobs as get_db_jobs, \
  save_job as save_db_job, \
  get_max_requested_distance, \
  get_max_requested_phrase_length, \
  get_completed_job_stats as get_db_completed_job_stats, get_phrase_by_words
from exceptions.http_base import BadRequestException
from models.factories import phrase_factory
from models.lm import Job, Status, JobStatBlock, EMPTY_JOB_STAT_BLOCK
from util.infrastructure.response_list_modifiers import PageInfo

def get_next_job() -> Job:
  jobs, job_ct = get_db_jobs(status=Status.REQUESTED, include_words=True, page_info=PageInfo(1, 1))
  if job_ct == 0:
    return None
  
  return jobs[0]

def get_jobs(status:Status = None, include_words:bool = False, page_info:PageInfo = None) -> tuple[list[Job], int]:
  grievances = []
  
  if status is not None and not isinstance(status, Status):
    grievances.append('a status must be a Status.')
  
  if not isinstance(include_words, bool):
    grievances.append('the "include words" flag must be a boolean.')
  
  if page_info is not None and not isinstance(page_info, PageInfo):
    grievances.append('page info must be a PageInfo.')
  
  if len(grievances) > 0:
    raise TypeError('\n'.join(grievances))
  
  return get_db_jobs(status=status, include_words=include_words, page_info=page_info)

def save_job(job:Job) -> Job:
  grievances = []
  
  if job.id is None:
    if job.phrase is None:
      grievances.append('a new job must have a phrase.')
    
    job.status = Status.REQUESTED
    job.calculation_runtime = None
    job.storage_runtime = None
    job.total_runtime = None
  
  if isinstance(job.phrase, str):
    job.phrase = phrase_factory.build(job.phrase)
    
  if job.phrase is not None and job.phrase.id is not None:
    saved_phrase = get_phrase_by_words(job.phrase.words)
    if saved_phrase is not None:
      dup_jobs, dup_job_ct = get_db_jobs(phrase=saved_phrase, minimum_request_distance=job.requested_distance)
      
      if dup_job_ct > 0:
        grievances.append(f'all phrases within edit distance {max(dup.requested_distance for dup in dup_jobs)} of the phrase "{job.phrase.full_phrase}" have already been requested.')
  
  if len(grievances) > 0:
    raise BadRequestException('\n'.join(grievances))
  
  return save_db_job(job)

def get_completed_job_stats(requested_distance:int = None, phrase_length:int = None) -> JobStatBlock:
  jobs, job_ct = get_jobs(status=Status.COMPLETED)
  if job_ct == 0:
    return EMPTY_JOB_STAT_BLOCK
  
  grievances = []
  requested_distances = tuple()
  phrase_lengths = tuple()
  
  if requested_distance is None:
    requested_distances = tuple(range(get_max_requested_distance(Status.COMPLETED) + 1))
  elif isinstance(requested_distance, int):
    requested_distances = (requested_distance, )
  else:
    grievances.append('a requested distance must be an integer.')
  
  if phrase_length is None:
    if requested_distance is None or isinstance(requested_distance, int):
      max_requested_distance = get_max_requested_phrase_length(status = Status.COMPLETED, requested_distance=requested_distance) + 1
      phrase_lengths = tuple(range(max_requested_distance))
  elif isinstance(phrase_length, int):
    phrase_lengths = (phrase_length, )
  else:
    grievances.append('a phrase length must be an integer.')
  
  if len(grievances) > 0:
    raise TypeError('\n'.join(grievances))
  
  broken_down = set()
  for _requested_distance in requested_distances:
    for _phrase_length in phrase_lengths:
      job_stats = get_db_completed_job_stats(_requested_distance, _phrase_length)
      if job_stats is not None:
        broken_down.add(job_stats)
  
  aggregated = set()
  if requested_distance is None and phrase_length is None:
    aggregated = get_db_completed_job_stats(requested_distance=None, phrase_length=None)
  
  return JobStatBlock(broken_down, aggregated)