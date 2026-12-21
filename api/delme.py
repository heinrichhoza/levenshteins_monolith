from job_processor_entry import process_job
from logic.jobs import get_next_job, save_job, get_jobs
from logic.phrases import get_phrase_by_words, get_phrases
from logic.words import get_words
from models.factories import job_factory
from models.http import HTTPMIMETypes
from models.lm import Job, Phrase, Word, Status
from util.infrastructure.http import serialize_by_field_to_yaml
from util.infrastructure.response_list_modifiers import PageInfo

if __name__ == '__main__':
  x = 1
  
  jobs = get_jobs(status=Status.COMPLETED, include_words=True, page_info=PageInfo(1, 50))
  print(serialize_by_field_to_yaml(jobs))
  print(f'(got {len(jobs)} jobs.)')