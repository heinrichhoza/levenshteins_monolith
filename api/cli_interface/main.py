import time
from time import sleep

from cli_interface.calculations import get_phrases_from_phrase
from logic.jobs import get_jobs, save_job
from models.lm import Job, Status

def recurse() -> None:
  while True:
    job = get_job()
    if job is None:
      break
    
    process_job(job)

def get_job() -> Job:
  job = None
  
  while job is None:
    jobs = get_jobs(status=Status.REQUESTED)
    
    if len(jobs) == 0:
      sleep(30)
    else:
      job = jobs[0]
      break
  
  return job

def process_job(job:Job) -> None:
  job.status = Status.IN_PROGRESS
  save_job(job)
  
  start_time = time.time()
  
  source_phrase = job.phrase
  results = get_phrases_from_phrase(source_phrase.full_phrase)
  
  end_calc_time = time.time()
  job.calculation_runtime = end_calc_time - start_time
  
  # TO DO: store results
  
  end_storage_time = time.time()
  job.storage_runtime = end_storage_time - end_calc_time
  job.total_runtime = end_storage_time - start_time
  job.status = Status.COMPLETED
  save_job(job)

if __name__ == '__main__':
  recurse()