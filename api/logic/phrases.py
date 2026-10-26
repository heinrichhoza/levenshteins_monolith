from dao.db import get_phrases as get_db_phrases
from models.lm import Phrase
from util.infrastructure.response_list_modifiers import PageInfo, default_page_info

def get_phrase(phrase_id:int) -> Phrase:
  phrases, phrase_ct = get_db_phrases(phrase_id=phrase_id, include_words=True, page_info=PageInfo(1, None))
  
  if phrase_ct == 0:
    return None
  
  if phrase_ct == 1:
    return phrases[0]
  
  raise ValueError(f'found {phrase_ct} phrases with id {phrase_id}.')

def get_phrases(page_info:PageInfo = default_page_info) -> tuple[list[Phrase], int]:
  if page_info is None:
    page_info = default_page_info
  
  if not isinstance(page_info, PageInfo):
    raise TypeError('page info must be of type PageInfo.')
  
  return get_db_phrases(phrase_id=None, include_words=True, page_info=page_info)