from exceptions.http_base import BadRequestException
from logic.jobs import get_jobs, save_job
from models.factories import job_factory
from models.http import EndpointHelp, HTTPMIMETypes, EndpointData, HTTPStatusCodes, Response, HTTPHeaders
from models.lm import Job
from util.infrastructure.response_list_modifiers import PageInfo
from util.levenshtein.jobs import GetJobsQueryParams
from util.levenshtein.util import PaginationQueryParams

class Jobs:
  def __init__(self, jobs:list[Job], job_ct:int):
    self.jobs = jobs
    self.total_count = job_ct

def _get(environment:dict, headers:dict, path_params:dict, query_params:dict, body) -> Response:
  grievances = []
  
  status, status_error = GetJobsQueryParams.STATUS.get_value(query_params, return_error_message=True)
  if status_error is not None:
    grievances.append(status_error)
  
  page_number, page_number_error = PaginationQueryParams.PAGE_NUMBER.get_value(query_params, return_error_message=True)
  if page_number_error is not None:
    grievances.append(page_number_error)
  
  page_size, page_size_error = PaginationQueryParams.PAGE_SIZE.get_value(query_params, return_error_message=True)
  if page_size_error is not None:
    grievances.append(page_size_error)
  
  if len(grievances) > 0:
    raise BadRequestException('\n'.join(grievances))
  
  page_info = PageInfo(page_number, page_size)
  
  jobs, job_ct = get_jobs(status=status, include_words=True, page_info=page_info)
  return Response(Jobs(jobs, job_ct), HTTPStatusCodes.HTTP200)

get = EndpointData \
(
  _get,
  EndpointHelp(query_params=(PaginationQueryParams.PAGE_SIZE, PaginationQueryParams.PAGE_NUMBER), description='this gets a list of all jobs, sorted first by status and then by submit time.  it also get runtime stats for complete jobs.'),
  { HTTPMIMETypes.APPLICATION_JSON, HTTPMIMETypes.APPLICATION_XML, HTTPMIMETypes.APPLICATION_X_YAML, HTTPMIMETypes.APPLICATION_YAML },
  HTTPMIMETypes.APPLICATION_YAML
)

def _post(environment:dict, headers:dict, path_params:dict, query_params:dict, body) -> Response:
  content_type = headers.get(HTTPHeaders.CONTENT_TYPE)
  
  if isinstance(body, bytes):
    body = body.decode('utf-8')
  
  raw_body = str(body)
  job = job_factory.build_from_raw_text(raw_body, content_type=content_type)
  job = save_job(job)
  
  return Response(job, HTTPStatusCodes.HTTP200)

post = EndpointData \
(
  _post,
  EndpointHelp(description='this submits a new job.'),
  { HTTPMIMETypes.APPLICATION_JSON, HTTPMIMETypes.APPLICATION_XML, HTTPMIMETypes.APPLICATION_X_YAML, HTTPMIMETypes.APPLICATION_YAML },
  HTTPMIMETypes.APPLICATION_YAML
)

def _options(environment:dict, headers:dict, path_params:dict, query_params:dict, body) -> Response:
  return Response(None, HTTPStatusCodes.HTTP204)

options = EndpointData \
(
  _options,
  EndpointHelp(description='this answers cors preflight requests for this path.'),
  { HTTPMIMETypes.APPLICATION_JSON, HTTPMIMETypes.APPLICATION_XML, HTTPMIMETypes.APPLICATION_X_YAML, HTTPMIMETypes.APPLICATION_YAML },
  HTTPMIMETypes.APPLICATION_YAML
)