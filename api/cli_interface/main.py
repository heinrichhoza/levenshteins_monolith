import time
from time import sleep

from cli_interface.calculations import get_phrases_from_phrase
from logic.jobs import get_jobs, save_job
from logic.phrases import save_phrase
from models.lm import Job, Phrase, Status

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
  job.calculation_runtime = int((end_calc_time - start_time)*1000)
  
  job.phrase.similar_phrases = results
  job.phrase.max_calculated_distance = job.requested_distance
  save_phrase(phrase=Phrase(job.phrase.id, None, job.phrase.max_calculated_distance, job.phrase.similar_phrases))
  
  end_storage_time = time.time()
  job.storage_runtime = int((end_storage_time - end_calc_time)*1000)
  job.total_runtime = int((end_storage_time - start_time)*1000)
  job.status = Status.COMPLETED
  save_job(Job(job.id, None, None, job.status, job.calculation_runtime, job.storage_runtime, job.total_runtime))

if __name__ == '__main__':
  recurse()