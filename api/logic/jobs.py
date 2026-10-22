from models.lm import Job
from util.infrastructure.response_list_modifiers import PageInfo, default_page_info

def get_jobs(page_info:PageInfo = default_page_info) -> list[Job]:
  raise NotImplementedError()

def post_job(job:Job) -> Job:
  raise NotImplementedError()