from dao.db import get_phrase_by_words
from exceptions.http_base import BadRequestException
from models.factories.word_factory import build_list as build_word_list, build_list_from_raw_text as build_word_list_from_raw_text
from models.lm import Phrase
from util.levenshtein.util import get_int_or_none

def build(raw_phrase:[dict, str]) -> Phrase:
  if isinstance(raw_phrase, str):
    return build_from_raw_text(raw_phrase)
  
  if isinstance(raw_phrase, dict):
    return build_from_props(raw_phrase)
  
  raise TypeError('a phrase can only be built from a string or a dict.')

def build_from_raw_text(raw_tokens:str) -> Phrase:
  if not isinstance(raw_tokens, str):
    raise TypeError('a phrase\'s raw text must be a string.')
  
  raw_tokens = raw_tokens.lower()
  
  words = build_word_list_from_raw_text(raw_tokens)
  phrase = get_phrase_by_words(words)
  
  if phrase is None:
    return Phrase(None, words, None, None)
  
  return phrase

def build_from_props(props:dict) -> Phrase:
  if not isinstance(props, dict):
    raise TypeError('a phrase\'s properties must be a dict.')
  
  if 'phrase' in props:
    props = props['phrase']
  
  if 'words' not in props:
    raise BadRequestException('a phrase must have words.')
  
  phrase_id = get_int_or_none(props, ['id', 'phrase_id'], 'a phrase id')
  words = build_word_list(props['words'])
  
  if phrase_id is None:
    phrase = get_phrase_by_words(words)
    if phrase is not None:
      return phrase
  
  max_calculated_distance = get_int_or_none(props, ['max_calculated_distance'], 'a calculated distance')
  similar_phrases = dict()
  
  return Phrase(phrase_id, words, max_calculated_distance, similar_phrases)