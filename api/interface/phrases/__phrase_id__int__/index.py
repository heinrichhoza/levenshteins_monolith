from exceptions.http_base import BadRequestException, NotFoundException
from logic.phrases import get_phrase_by_id
from models.http import EndpointHelp, HTTPMIMETypes, EndpointData, HTTPStatusCodes, Response
from util.levenshtein.phrases import GetPhraseQueryParams

def _get(environment:dict, headers:dict, path_params:dict, query_params:dict, body) -> Response:
  phrase_id = path_params['phrase_id']
  
  max_similar_phrases_per_distance, max_similar_phrases_per_distance_error = GetPhraseQueryParams.MAX_SIMILAR_PHRASES_PER_DISTANCE.get_value(query_params, return_error_message=True)
  if max_similar_phrases_per_distance_error is not None:
    raise BadRequestException(max_similar_phrases_per_distance_error)
  
  if max_similar_phrases_per_distance is not None and max_similar_phrases_per_distance < 0:
    raise BadRequestException(f'{GetPhraseQueryParams.MAX_SIMILAR_PHRASES_PER_DISTANCE.param_name} can\'t be negative.')
  
  phrase = get_phrase_by_id(phrase_id, max_similar_phrases_per_distance=max_similar_phrases_per_distance)
  if phrase is None:
    raise NotFoundException(f'no phrase with id {phrase_id} exists.')
  
  return Response(phrase, HTTPStatusCodes.HTTP200)

get = EndpointData \
(
  _get,
  EndpointHelp(query_params=(GetPhraseQueryParams.MAX_SIMILAR_PHRASES_PER_DISTANCE, ), description='this gets a phrase by id, including its words and the phrases similar to it at each distance.'),
  { HTTPMIMETypes.APPLICATION_JSON, HTTPMIMETypes.APPLICATION_XML, HTTPMIMETypes.APPLICATION_X_YAML, HTTPMIMETypes.APPLICATION_YAML },
  HTTPMIMETypes.APPLICATION_YAML
)