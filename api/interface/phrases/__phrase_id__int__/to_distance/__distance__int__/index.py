from exceptions.http_base import BadRequestException, NotFoundException
from logic.phrases import get_phrase_by_id, get_phrases
from models.http import EndpointHelp, HTTPMIMETypes, EndpointData, HTTPStatusCodes, Response
from models.lm import PhrasesAtDistance
from util.infrastructure.response_list_modifiers import PageInfo
from util.levenshtein.phrases import GetPhraseQueryParams
from util.levenshtein.util import PaginationQueryParams

def _get(environment:dict, headers:dict, path_params:dict, query_params:dict, body) -> Response:
  grievances = []
  
  phrase_id = path_params['phrase_id']
  distance = path_params['distance']
  if distance < 0:
    grievances.append('a distance can\'t be negative.')
  
  filter_word, filter_word_error = GetPhraseQueryParams.FILTER_WORD.get_value(query_params, return_error_message=True)
  if filter_word_error is not None:
    grievances.append(filter_word_error)
  
  page_number, page_number_error = PaginationQueryParams.PAGE_NUMBER.get_value(query_params, return_error_message=True)
  if page_number_error is not None:
    grievances.append(page_number_error)
  
  page_size, page_size_error = PaginationQueryParams.PAGE_SIZE.get_value(query_params, return_error_message=True)
  if page_size_error is not None:
    grievances.append(page_size_error)
  
  if len(grievances) > 0:
    raise BadRequestException('\n'.join(grievances))
  
  page_info = PageInfo(page_number, page_size)
  
  if get_phrase_by_id(phrase_id, max_similar_phrases_per_distance=0) is None:
    raise NotFoundException(f'no phrase with id {phrase_id} exists.')
  
  phrases, phrase_ct = get_phrases(source_phrase=phrase_id, source_distance=distance, filter_word=filter_word, calculated_only=False, page_info=page_info)
  return Response(PhrasesAtDistance(distance, phrases, phrase_ct), HTTPStatusCodes.HTTP200)

get = EndpointData \
(
  _get,
  EndpointHelp(query_params=(PaginationQueryParams.PAGE_SIZE, PaginationQueryParams.PAGE_NUMBER), description='this gets the phrases whose edit distance from the phrase with the given id is exactly the given distance.'),
  { HTTPMIMETypes.APPLICATION_JSON, HTTPMIMETypes.APPLICATION_XML, HTTPMIMETypes.APPLICATION_X_YAML, HTTPMIMETypes.APPLICATION_YAML },
  HTTPMIMETypes.APPLICATION_YAML
)