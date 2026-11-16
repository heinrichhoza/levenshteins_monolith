import traceback

from processor_interface.cache import WORDS_BY_TOKEN, PHRASES_BY_FULL_PHRASE
from logic.calculations import get_phrases_from_phrase
from dao.db import save_word
from logic.jobs import get_jobs, save_job
from logic.phrases import save_phrase
from models.lm import Job, Phrase, Status, Word

import time
from time import sleep

from util.infrastructure.functions import get_type_name, format_exception_message_and_stack_trace
from util.infrastructure.logger import get_logger

def recurse() -> None:
  while True:
    job = None
    try:
      job = get_job()
    except Exception as e:
      get_logger().error(format_exception_message_and_stack_trace(e))
      get_logger().error('quitting due to the above error.')
      break
    
    if job is None:
      break
    
    try:
      process_job(job)
    except Exception as e:
      get_logger().error(format_exception_message_and_stack_trace(e))
      get_logger().error('quitting due to the above error.')
      break

def get_job() -> Job:
  job = None
  
  while job is None:
    jobs = get_jobs(status=Status.REQUESTED, include_words=True)
    
    if len(jobs) == 0:
      sleep(30)
    else:
      job = jobs[0]
      break
  
  return job

def process_job(job:Job) -> None:
  job.status = Status.IN_PROGRESS
  get_logger().debug(f'processing job {job.id}; getting phrases within edit distance {job.requested_distance} of "{job.phrase.full_phrase}".')
  save_job(job)
  
  start_time = time.time()
  source_phrase = job.phrase
  calced_results = get_phrases_from_phrase(phrase=source_phrase.full_phrase, max_distance=job.requested_distance, ignore_spaces=False)
  
  end_calc_time = time.time()
  job.calculation_runtime = int((end_calc_time - start_time)*1000)
  
  def get_word(token:str) -> Word:
    if token in WORDS_BY_TOKEN:
      return WORDS_BY_TOKEN[token]
    
    return save_word(Word(None, token))
  
  def get_phrase(full_phrase:str) -> Phrase:
    if full_phrase in PHRASES_BY_FULL_PHRASE:
      return PHRASES_BY_FULL_PHRASE[full_phrase]
    
    tokens = full_phrase.split(' ')
    words = [get_word(token) for token in tokens]
    target_phrase = Phrase(None, words, None, None)
    target_phrase = save_phrase(target_phrase)
    
    PHRASES_BY_FULL_PHRASE[target_phrase.full_phrase] = target_phrase
    
    return target_phrase
  saved_results = dict()
  for distance in calced_results:
    saved_results[distance] = set()
    for target_full_phrase in calced_results[distance]:
      saved_results[distance].add(get_phrase(target_full_phrase))
  
  job.phrase.similar_phrases = saved_results
  job.phrase.max_calculated_distance = job.requested_distance
  save_phrase(phrase=Phrase(job.phrase.id, None, job.phrase.max_calculated_distance, job.phrase.similar_phrases))
  
  end_storage_time = time.time()
  job.storage_runtime = int((end_storage_time - end_calc_time)*1000)
  job.total_runtime = int((end_storage_time - start_time)*1000)
  job.status = Status.COMPLETED
  save_job(Job(job.id, None, None, job.status, job.calculation_runtime, job.storage_runtime, job.total_runtime))
  
  get_logger().debug(f'for job {job.id}, calculation runtime was {job.calculation_runtime}, storage runtime was {job.storage_runtime} and the total runtime was {job.total_runtime}.\n')

if __name__ == '__main__':
  recurse()