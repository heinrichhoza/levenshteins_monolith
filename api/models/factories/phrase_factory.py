from dao.db import get_phrase_by_words
from exceptions.http_base import BadRequestException
from models.factories.word_factory import build_list as build_word_list, build_list_from_raw_text as build_word_list_from_raw_text
from models.lm import Phrase
from util.levenshtein.util import get_int_or_none

def build_from_props(props:[dict, str]) -> Phrase:
  if not isinstance(props, (dict, str)):
    raise TypeError('a phrase can only be built from a string or a dict.')
  
  if isinstance(props, str):
    words = build_word_list_from_raw_text(props)
    phrase = get_phrase_by_words(words)
    
    if phrase is None:
      return Phrase(None, words, None, None)
    
    return phrase
  
  if 'phrase' in props:
    props = props['phrase']
  
  if 'words' not in props:
    raise BadRequestException('a phrase must have words.')
  
  phrase_id = get_int_or_none(props, ['id', 'phrase_id'], 'a phrase id')
  words = build_word_list(props['words'])
  
  max_calculated_distance = get_int_or_none(props, ['max_calculated_distance'], 'a calculated distance')
  similar_phrases = dict()
  
  return Phrase(phrase_id, words, max_calculated_distance, similar_phrases)