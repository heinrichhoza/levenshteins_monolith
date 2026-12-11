from exceptions.http_base import BadRequestException
from logic.jobs import get_completed_job_stats
from models.http import EndpointHelp, HTTPMIMETypes, EndpointData, HTTPStatusCodes, Response
from util.levenshtein.jobs import GetJobStatsQueryParams

def _get(environment:dict, headers:dict, path_params:dict, query_params:dict, body) -> Response:
  grievances = []
  
  requested_distance, requested_distance_error = GetJobStatsQueryParams.REQUESTED_DISTANCE.get_value(query_params, return_error_message=True)
  if requested_distance_error is not None:
    grievances.append(requested_distance_error)
  
  phrase_length, phrase_length_error = GetJobStatsQueryParams.PHRASE_LENGTH.get_value(query_params, return_error_message=True)
  if phrase_length_error is not None:
    grievances.append(phrase_length_error)
  
  if len(grievances) > 0:
    raise BadRequestException('\n'.join(grievances))
  
  stats = get_completed_job_stats(requested_distance=requested_distance, phrase_length=phrase_length)
  return Response(stats, HTTPStatusCodes.HTTP200, use_public_fields_only=False)

get = EndpointData \
(
  _get,
  EndpointHelp(query_params=(GetJobStatsQueryParams.REQUESTED_DISTANCE, GetJobStatsQueryParams.PHRASE_LENGTH), description='this gets runtime stats for completed jobs, optionally filtered by requested distance and phrase length.'),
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