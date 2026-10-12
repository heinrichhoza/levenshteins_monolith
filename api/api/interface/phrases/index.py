from logic.phrases import get_phrases
from models.http import EndpointHelp, HTTPMIMETypes, EndpointData, HTTPStatusCodes, Message, Response

class Phrases:
  def __init__(self, phrases):
    self.phrases = phrases

def _get(environment:dict, headers:dict, path_params:dict, query_params:dict, body) -> Response:
  # i could add pagination here ... if i felt like putting in some effort.  maybe later.
  phrases = get_phrases()
  return Response(Phrases(phrases), HTTPStatusCodes.HTTP200)

get = EndpointData \
(
  _get,
  EndpointHelp(description='this allows an HTTP client to get a message and ensure that requests work.'),
  { HTTPMIMETypes.APPLICATION_JSON, HTTPMIMETypes.APPLICATION_XML, HTTPMIMETypes.APPLICATION_X_YAML, HTTPMIMETypes.APPLICATION_YAML },
  HTTPMIMETypes.APPLICATION_YAML
)