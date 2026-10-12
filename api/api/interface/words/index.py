from logic.words import get_words, get_word_ct
from models.http import EndpointHelp, HTTPMIMETypes, EndpointData, HTTPStatusCodes, Response
from util.infrastructure.response_list_modifiers import PageInfo
from util.levenshtein.words import GetWordsQueryParams

class Words:
  def __init__(self, words, total_count):
    self.words = words
    self.total_count = total_count

def _get(environment:dict, headers:dict, path_params:dict, query_params:dict, body) -> Response:
  grievances = []
  
  page_number, page_number_error = GetWordsQueryParams.PAGE_NUMBER.get_value(query_params, return_error_message=True)
  if page_number_error is not None:
    grievances.append(page_number_error)
  
  page_size, page_size_error = GetWordsQueryParams.PAGE_SIZE.get_value(query_params, return_error_message=True)
  if page_size_error is not None:
    grievances.append(page_size_error)
  
  if len(grievances) > 0:
    raise BaseException('\n'.join(grievances))
  
  page = PageInfo(page_number, page_size)
  
  words = get_words(include_unmatchable_words=False, page=page)
  word_ct = get_word_ct(include_unmatchable_words=False)
  
  return Response(Words(words, word_ct), HTTPStatusCodes.HTTP200)

get = EndpointData \
(
  _get,
  EndpointHelp(description='this allows an HTTP client to get a message and ensure that requests work.'),
  { HTTPMIMETypes.APPLICATION_JSON, HTTPMIMETypes.APPLICATION_XML, HTTPMIMETypes.APPLICATION_X_YAML, HTTPMIMETypes.APPLICATION_YAML },
  HTTPMIMETypes.APPLICATION_YAML
)