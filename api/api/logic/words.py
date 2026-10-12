from dao.db import get_words as get_db_words, get_word_ct as get_db_word_ct
from util.infrastructure.response_list_modifiers import PageInfo, default_page_info

def get_words(include_unmatchable_words:bool = False, page:PageInfo = default_page_info) -> list[str]:
  grievances = []
  
  if not isinstance(include_unmatchable_words, bool):
    grievances.append('the "include unmatchable words" flag must be a boolean.')
  
  if not isinstance(page, PageInfo):
    grievances.append('a page must be a PageInfo.')
  
  if len(grievances) > 0:
    raise TypeError('\n'.join(grievances))
  
  return get_db_words(include_unmatchable_words=include_unmatchable_words, page=page)

def get_word_ct(include_unmatchable_words:bool = False) -> int:
  if not isinstance(include_unmatchable_words, bool):
    raise TypeError('the "unmatchable words" flag must be a boolean.')
  
  return get_db_word_ct(include_unmatchable_words=include_unmatchable_words)