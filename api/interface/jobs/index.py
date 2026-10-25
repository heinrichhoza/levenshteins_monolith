from logic.jobs import get_jobs, post_job
from models.factories import job_factory
from models.http import EndpointHelp, HTTPMIMETypes, EndpointData, HTTPStatusCodes, Response, HTTPHeaders
from util.infrastructure.response_list_modifiers import PageInfo
from util.levenshtein.util import PaginationQueryParams

def _get(environment:dict, headers:dict, path_params:dict, query_params:dict, body) -> Response:
  grievances = []
  
  page_number, page_number_error = PaginationQueryParams.PAGE_NUMBER.get_value(query_params, return_error_message=True)
  if page_number_error is not None:
    grievances.append(page_number_error)
  
  page_size, page_size_error = PaginationQueryParams.PAGE_SIZE.get_value(query_params, return_error_message=True)
  if page_size_error is not None:
    grievances.append(page_size_error)
  
  if len(grievances) > 0:
    raise BaseException('\n'.join(grievances))
  
  page_info = PageInfo(page_number, page_size)
  
  jobs = get_jobs(page_info)
  return Response(jobs, HTTPStatusCodes.HTTP200)

get = EndpointData \
(
  _get,
  EndpointHelp(query_params=(PaginationQueryParams.PAGE_SIZE, PaginationQueryParams.PAGE_NUMBER), description='this gets a list of all jobs, sorted first by status and then by submit time.  it also get runtime stats for complete jobs.'),
  { HTTPMIMETypes.APPLICATION_JSON, HTTPMIMETypes.APPLICATION_XML, HTTPMIMETypes.APPLICATION_X_YAML, HTTPMIMETypes.APPLICATION_YAML },
  HTTPMIMETypes.APPLICATION_YAML
)

def _post(environment:dict, headers:dict, path_params:dict, query_params:dict, body) -> Response:
  content_type = headers.get(HTTPHeaders.CONTENT_TYPE)
  
  job = job_factory.build_from_raw_text(body, content_type=content_type)
  job = post_job(job)
  
  return Response(job, HTTPStatusCodes.HTTP200)

post = EndpointData \
(
  _post,
  EndpointHelp(description='this submits a new job.'),
  { HTTPMIMETypes.APPLICATION_JSON, HTTPMIMETypes.APPLICATION_XML, HTTPMIMETypes.APPLICATION_X_YAML, HTTPMIMETypes.APPLICATION_YAML },
  HTTPMIMETypes.APPLICATION_YAML
)