from models.http import FormParams
from models.lm import Status, STATUS_LOOKUP

def get_status(raw_value:str) -> Status:
  if raw_value is None:
    return None
  
  if isinstance(raw_value, str):
    try:
      raw_value = int(raw_value)
    except ValueError:
      pass
  
  if (not isinstance(raw_value, int) and not isinstance(raw_value, str)) or raw_value not in STATUS_LOOKUP:
    raise ValueError(f'"{raw_value}" is not a valid status.')
  
  return STATUS_LOOKUP[raw_value]

class GetJobsQueryParams(FormParams):
  STATUS = 'status', False, get_status, 'job status', 'a job status', None, 'either the name or id of a status to filter jobs by; one of %s' % (', '.join(['"%s" (%s)' % (status.status_id, status.status_name) for status in Status]), )

class GetJobStatsQueryParams(FormParams):
  REQUESTED_DISTANCE = 'requested_distance', False, int, 'integer', 'an integer', None, 'if included, only stats for completed jobs with this requested distance will be returned.'
  PHRASE_LENGTH      = 'phrase_length',      False, int, 'integer', 'an integer', None, 'if included, only stats for completed jobs whose phrases have this length will be returned.'