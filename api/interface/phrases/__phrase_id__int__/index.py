from exceptions.http_base import NotFoundException
from logic.phrases import get_phrase_by_id
from models.http import EndpointHelp, HTTPMIMETypes, EndpointData, HTTPStatusCodes, Response

def _get(environment:dict, headers:dict, path_params:dict, query_params:dict, body) -> Response:
  phrase_id = path_params['phrase_id']
  
  phrase = get_phrase_by_id(phrase_id)
  if phrase is None:
    raise NotFoundException(f'no phrase with id {phrase_id} exists.')
  
  return Response(phrase, HTTPStatusCodes.HTTP200)

get = EndpointData \
(
  _get,
  EndpointHelp(description='this gets a phrase by id, including its words.'),
  { HTTPMIMETypes.APPLICATION_JSON, HTTPMIMETypes.APPLICATION_XML, HTTPMIMETypes.APPLICATION_X_YAML, HTTPMIMETypes.APPLICATION_YAML },
  HTTPMIMETypes.APPLICATION_YAML
)