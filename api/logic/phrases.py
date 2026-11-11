from dao.db import get_phrase_by_words as get_db_phrase_by_words, get_word_by_content, get_phrases as get_db_phrases, save_phrase as save_phrase_to_db
from models.lm import Phrase, Word, PhrasesAtDistance
from util.infrastructure.response_list_modifiers import PageInfo, default_page_info

def get_phrase_by_id(phrase_id:int, max_similar_phrases_per_distance:int = None) -> Phrase:
  phrases, phrase_ct = get_db_phrases(target_phrase=phrase_id, include_words=True, page_info=PageInfo(1, None))
  
  if phrase_ct == 0:
    return None
  
  if phrase_ct > 1:
    raise ValueError(f'found {phrase_ct} phrases with id {phrase_id}.')
  
  result = phrases[0]
  
  if max_similar_phrases_per_distance == 0:
    return result
  
  similar_phrases = dict()
  similar_phrases[0] = PhrasesAtDistance(0, (result, ), 1)
  result.similar_phrases = similar_phrases
  
  if result.max_calculated_distance == 0:
    return result
  
  for distance in range(1, result.max_calculated_distance + 1):
    target_phrases, target_phrase_ct = get_db_phrases(target_phrase=None, calculated_only=False, source_phrase=result, source_distance=distance, page_info=PageInfo(1, max_similar_phrases_per_distance))
    
    similar_phrases[distance] = PhrasesAtDistance(distance, tuple(target_phrases), target_phrase_ct)
  
  return result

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
    result = save_phrase(Phrase(None, result, None, None))
  
  return result

def get_phrases(source_phrase:[Phrase, int] = None, source_distance:int = None, page_info:PageInfo = default_page_info) -> tuple[list[Phrase], int]:
  if page_info is None:
    page_info = default_page_info
  
  if not isinstance(page_info, PageInfo):
    raise TypeError('page info must be of type PageInfo.')
  
  return get_db_phrases(target_phrase=None, source_phrase=source_phrase, source_distance=source_distance, include_words=True, page_info=page_info)

def save_phrase(phrase:Phrase) -> Phrase:
  grievances = []
  save_me = Phrase(phrase.id, phrase.words, phrase.max_calculated_distance, phrase.similar_phrases)
  
  if phrase.id is None:
    if phrase.words is None:
      grievances.append('a phrase must have at least one word.')
    
    save_me.max_calculated_distance = 0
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