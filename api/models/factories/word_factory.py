from dao.db import get_word_by_content
from exceptions.http_base import BadRequestException
from models.lm import Word
from util.levenshtein.util import get_int_or_none

def build_list(raw_tokens:[dict, str]) -> list[Word]:
  if isinstance(raw_tokens, dict):
    return build_list_from_props(raw_tokens)
  elif isinstance(raw_tokens, str):
    return build_list_from_raw_text(raw_tokens)
  
  raise TypeError('a word list can only be built from a dictionary or a string.')

def build_list_from_props(props:dict) -> list[Word]:
  if not isinstance(props, dict):
    raise TypeError('a word list\'s properties must be a dictionary.')
  
  if 'words' in props:
    props = props['words']
  
  result = []
  for word in props:
    word_id = get_int_or_none(word, ['id', 'word_id'], 'a word id')
    
    if 'word' not in props:
      raise BadRequestException('each word must have an id and a word.')
    
    word_content = _strip_word_content(props['word'])
    
    result.append(Word(word_id, word_content))
  
  return result

def build_list_from_raw_text(raw_tokens:str) -> list[Word]:
  if not isinstance(raw_tokens, str):
    raise TypeError('a word list\'s raw text must be a string.')
  
  tokens = raw_tokens.split(' ')
  words  = list()
  for token in tokens:
    word = _strip_word_content(token)
    word = get_word_by_content(token)
    if word is None:
      word = Word(None, token)
    
    words.append(word)
  
  return words

def _strip_word_content(word:str) -> str:
  result = word.replace("'", '') \
               .lower()
  
  bad_chars = []
  for c in result:
    if (c < 'a' or 'z' < c) and c != ' ':
      bad_chars.append(c)
  
  if len(bad_chars) > 0:
    bad_chars = ', '.join(f'"{c}"' for c in bad_chars)
    raise BadRequestException(f'each word must have only apostrophes and letters.  (your phrase had these invalid characters: {bad_chars})')
  
  return result