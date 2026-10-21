from logic.phrases import get_phrases
from models.http import EndpointHelp, HTTPMIMETypes, EndpointData, HTTPStatusCodes, Message, Response

class Phrases:
  def __init__(self, phrases, phrase_ct):
    self.phrases = phrases
    self.total_count = phrase_ct

def _get(environment:dict, headers:dict, path_params:dict, query_params:dict, body) -> Response:
  # TODO: add pagination
  phrases, phrase_ct = get_phrases()
  return Response(Phrases(phrases, phrase_ct), HTTPStatusCodes.HTTP200)

get = EndpointData \
(
  _get,
  EndpointHelp(description='this gets a list of all stored phrases without any distances to other phrases.  to get a phrase\'s distances to other phrases, get the specific phrase by id.'),
  { HTTPMIMETypes.APPLICATION_JSON, HTTPMIMETypes.APPLICATION_XML, HTTPMIMETypes.APPLICATION_X_YAML, HTTPMIMETypes.APPLICATION_YAML },
  HTTPMIMETypes.APPLICATION_YAML
)