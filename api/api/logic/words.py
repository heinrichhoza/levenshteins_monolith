from dao.db import get_words as get_db_words, get_word_ct as get_db_word_ct
from models.phrase import Word
from util.infrastructure.response_list_modifiers import PageInfo, default_page_info

def get_words(word_part:str = None, include_unmatchable_words:bool = False, page:PageInfo = default_page_info) -> tuple[list[Word], int]:
  grievances = []
  
  if word_part is not None and not isinstance(word_part, str):
    grievances.append('a part of a word must be a string.')
  
  if not isinstance(include_unmatchable_words, bool):
    grievances.append('the "include unmatchable words" flag must be a boolean.')
  
  if not isinstance(page, PageInfo):
    grievances.append('a page must be a PageInfo.')
  
  if len(grievances) > 0:
    raise TypeError('\n'.join(grievances))
  
  words = get_db_words(word_part=word_part, include_unmatchable_words=include_unmatchable_words, page_info=page)
  word_ct = get_db_word_ct(word_part=word_part, include_unmatchable_words=include_unmatchable_words)
  
  return words, word_ct