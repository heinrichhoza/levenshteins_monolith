from dao.db import get_phrase_by_words as get_db_phrase_by_words, get_word_by_content, get_phrases as get_db_phrases, save_phrase as save_phrase_to_db
from models.lm import Phrase, Word
from util.infrastructure.response_list_modifiers import PageInfo, default_page_info

def get_phrase_by_id(phrase_id:int) -> Phrase:
  phrases, phrase_ct = get_db_phrases(phrase_id=phrase_id, include_words=True, page_info=PageInfo(1, None))
  
  if phrase_ct == 0:
    return None
  
  if phrase_ct == 1:
    return phrases[0]
  
  raise ValueError(f'found {phrase_ct} phrases with id {phrase_id}.')

def get_phrase_by_words(word_list:list, create_if_not_exists:bool = False) -> Phrase:
  content = []
  for word in word_list:
    if isinstance(word, str):
      _next = get_word_by_content(word)
      if _next is None:
        return None
      
      content.append(_next)
    elif isinstance(word, Word):
      content.append(word)
    else:
      raise TypeError('a word must be a string or a Word.')
  
  result = get_db_phrase_by_words(content)
  
  if create_if_not_exists and result is None:
    result = save_phrase(Phrase(None, result, 0, dict()))
  
  return result

def get_phrases(page_info:PageInfo = default_page_info) -> tuple[list[Phrase], int]:
  if page_info is None:
    page_info = default_page_info
  
  if not isinstance(page_info, PageInfo):
    raise TypeError('page info must be of type PageInfo.')
  
  return get_db_phrases(phrase_id=None, include_words=True, page_info=page_info)

def save_phrase(phrase:Phrase) -> Phrase:
  grievances = []
  save_me = Phrase(phrase.id, phrase.words, phrase.max_calculated_distance, phrase.similar_phrases)
  
  if phrase.id is None:
    if phrase.words is None:
      grievances.append('a phrase must have at least one word.')
    
    save_me.max_calculated_distance = 0
    save_me.similar_phrases = None
  else:
    save_me.words = None
  
  result = save_phrase_to_db(save_me)
  if result.id is None:
    result.id = phrase.id
  if result.words is None:
    result.words = phrase.words
    if result.words is not None:
      result.full_phrase = ' '.join(word.word for word in result.words)
  if result.similar_phrases is None:
    result.similar_phrases = phrase.similar_phrases
  if result.max_calculated_distance is None:
    result.max_calculated_distance = phrase.max_calculated_distance
  
  return result