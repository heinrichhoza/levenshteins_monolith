from exceptions.http_base import BadRequestException
from models.factories.word_factory import build_list_from_raw_text as build_word_list_from_raw_text
from models.lm import Phrase

def build_from_props(props:[dict, str]) -> Phrase:
  if isinstance(props, str):
    return Phrase(None, build_word_list_from_raw_text(props), None, None)
  
  if 'phrase' in props:
    props = props['phrase']
  
  phrase_id = None
  if 'id' in props:
    phrase_id = props['id']
  elif 'phrase_id' in props:
    phrase_id = props['phrase_id']
  
  try:
    phrase_id = int(phrase_id)
  except ValueError:
    raise BadRequestException('a phrase id must be an integer.')
  
  