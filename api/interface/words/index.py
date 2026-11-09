from exceptions.http_base import BadRequestException
from logic.words import get_words
from models.http import EndpointHelp, HTTPMIMETypes, EndpointData, HTTPStatusCodes, Response
from util.infrastructure.response_list_modifiers import PageInfo
from util.levenshtein.util import PaginationQueryParams
from util.levenshtein.words import GetWordsQueryParams

class Words:
  def __init__(self, words, total_count):
    self.words = words
    self.total_count = total_count

def _get(environment:dict, headers:dict, path_params:dict, query_params:dict, body) -> Response:
  grievances = []
  
  word_part, word_part_error = GetWordsQueryParams.WORD_PART.get_value(query_params, return_error_message=True)
  if word_part_error is not None:
    grievances.append(word_part_error)
  
  page_number, page_number_error = PaginationQueryParams.PAGE_NUMBER.get_value(query_params, return_error_message=True)
  if page_number_error is not None:
    grievances.append(page_number_error)
  
  page_size, page_size_error = PaginationQueryParams.PAGE_SIZE.get_value(query_params, return_error_message=True)
  if page_size_error is not None:
    grievances.append(page_size_error)
  
  if len(grievances) > 0:
    raise BadRequestException('\n'.join(grievances))
  
  page_info = PageInfo(page_number, page_size)
  
  words, word_ct = get_words(word_part=word_part, include_unmatchable_words=False, page_info=page_info)
  
  return Response(Words(words, word_ct), HTTPStatusCodes.HTTP200)

get = EndpointData \
(
  _get,
  EndpointHelp(query_params=(GetWordsQueryParams.WORD_PART, PaginationQueryParams.PAGE_SIZE, PaginationQueryParams.PAGE_NUMBER), description='gets a list of words that are used to build phrases and their IDs.'),
  { HTTPMIMETypes.APPLICATION_JSON, HTTPMIMETypes.APPLICATION_XML, HTTPMIMETypes.APPLICATION_X_YAML, HTTPMIMETypes.APPLICATION_YAML },
  HTTPMIMETypes.APPLICATION_YAML
)