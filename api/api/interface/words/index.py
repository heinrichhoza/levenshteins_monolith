from logic.words import get_words
from models.http import EndpointHelp, HTTPMIMETypes, EndpointData, HTTPStatusCodes, Message, Response

class Words:
  def __init__(self, words):
    self.words = words

def _get(environment:dict, headers:dict, path_params:dict, query_params:dict, body) -> Response:
  # i could add pagination here ... if i felt like putting in some effort.  maybe later.
  words = get_words()
  return Response(Words(words), HTTPStatusCodes.HTTP200)

get = EndpointData \
(
  _get,
  EndpointHelp(description='this allows an HTTP client to get a message and ensure that requests work.'),
  { HTTPMIMETypes.APPLICATION_JSON, HTTPMIMETypes.APPLICATION_XML, HTTPMIMETypes.APPLICATION_X_YAML, HTTPMIMETypes.APPLICATION_YAML },
  HTTPMIMETypes.APPLICATION_YAML
)