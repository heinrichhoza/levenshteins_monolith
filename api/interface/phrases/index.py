from logic.phrases import get_phrases
from models.http import EndpointHelp, HTTPMIMETypes, EndpointData, HTTPStatusCodes, Response
from util.infrastructure.response_list_modifiers import PageInfo
from util.levenshtein.phrases import GetPhraseQueryParams
from util.levenshtein.util import PaginationQueryParams

class Phrases:
  def __init__(self, phrases, phrase_ct):
    self.phrases = phrases
    self.total_count = phrase_ct

def _get(environment:dict, headers:dict, path_params:dict, query_params:dict, body) -> Response:
  grievances = []
  
  filter_word, filter_word_error = GetPhraseQueryParams.FILTER_WORD.get_value(query_params, return_error_message=True)
  if filter_word_error is not None:
    grievances.append(filter_word_error)
  
  page_number, page_number_error = PaginationQueryParams.PAGE_NUMBER.get_value(query_params, return_error_message=True)
  if page_number_error is not None:
    grievances.append(page_number_error)
  
  if PaginationQueryParams.PAGE_NUMBER.param_name in query_params:
    page_size, page_size_error = PaginationQueryParams.PAGE_SIZE.get_value(query_params, return_error_message=True)
    if page_size_error is not None:
      grievances.append(page_size_error)
  else:
    page_size = None
  
  if len(grievances) > 0:
    raise BaseException('\n'.join(grievances))
  
  page_info = PageInfo(page_number, page_size)
  
  phrases, phrase_ct = get_phrases(filter_word=filter_word, page_info=page_info)
  return Response(Phrases(phrases, phrase_ct), HTTPStatusCodes.HTTP200)

get = EndpointData \
(
  _get,
  EndpointHelp(query_params=(PaginationQueryParams.PAGE_SIZE, PaginationQueryParams.PAGE_NUMBER), description='this gets a list of all stored phrases without any distances to other phrases.  to get a phrase\'s distances to other phrases, get the specific phrase by id.'),
  { HTTPMIMETypes.APPLICATION_JSON, HTTPMIMETypes.APPLICATION_XML, HTTPMIMETypes.APPLICATION_X_YAML, HTTPMIMETypes.APPLICATION_YAML },
  HTTPMIMETypes.APPLICATION_YAML
)