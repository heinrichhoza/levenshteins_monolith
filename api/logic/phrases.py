from dao.db import get_phrase_by_words as get_db_phrase_by_words, get_word_by_content, get_phrases as get_db_phrases, save_phrase as save_phrase_to_db
from models.lm import Phrase, Word, PhrasesAtDistance
from util.infrastructure.response_list_modifiers import PageInfo, default_page_info

def get_phrase_by_id(phrase_id:int, max_similar_phrases_per_distance:int = 0, include_words_in_similar_phrases:bool = False) -> Phrase:
  if max_similar_phrases_per_distance is None:
    max_similar_phrases_per_distance = 0
  
  grievances = []
  
  if not isinstance(phrase_id, int):
    grievances.append('a phrase id must be an integer.')
  
  if not isinstance(max_similar_phrases_per_distance, int) or max_similar_phrases_per_distance < 0:
    grievances.append('the max similar phrases per distance must be a nonnegative integer.')
  
  if not isinstance(include_words_in_similar_phrases, bool):
    grievances.append('the "include words in similar phrases" flag must be a boolean.')
  
  if len(grievances) > 0:
    raise TypeError('\n'.join(grievances))
  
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
    target_phrases, target_phrase_ct = get_db_phrases(target_phrase=None, calculated_only=False, source_phrase=result, source_distance=distance, include_words=include_words_in_similar_phrases, page_info=PageInfo(1, max_similar_phrases_per_distance))
    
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

def get_phrases(source_phrase:[Phrase, int] = None, source_distance:int = None, filter_word:[str, Word, int] = None, calculated_only:bool = True, include_words:bool = True, page_info:PageInfo = default_page_info) -> tuple[list[Phrase], int]:
  if isinstance(filter_word, str):
    filter_word = get_word_by_content(filter_word).id
  elif isinstance(filter_word, Word):
    filter_word = filter_word.id
  
  if page_info is None:
    page_info = default_page_info
  
  grievances = []
  
  if source_phrase is not None and not isinstance(source_phrase, (Phrase, int)):
    grievances.append('a source phrase must be None, a Phrase or an integer (a phrase id).')
  
  if source_distance is not None and (not isinstance(source_distance, int) or source_distance < 0):
    grievances.append('a source distance must be a non-negative integer.')
  
  if filter_word is not None and not isinstance(filter_word, (Word, int)):
    grievances.append('a word filter must be None, a Word or an integer (a word id).')
  
  if not isinstance(include_words, bool):
    grievances.append('the "include words" flag must be a boolean.')
  
  if not isinstance(page_info, PageInfo):
    grievances.append('page info must be None or a PageInfo.')
  
  if len(grievances) > 0:
    raise TypeError('\n'.join(grievances))
  
  return get_db_phrases(target_phrase=None, source_phrase=source_phrase, source_distance=source_distance, filter_word=filter_word, calculated_only=calculated_only, include_words=include_words, page_info=page_info)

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