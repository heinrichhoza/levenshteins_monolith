from dao.db import get_phrases as get_db_phrases
from models.phrase import Phrase
from util.infrastructure.response_list_modifiers import PageInfo, default_page_info

def get_phrases(page_info:PageInfo = default_page_info) -> tuple[list[Phrase], int]:
  if page_info is None:
    page_info = default_page_info
  
  if not isinstance(page_info, PageInfo):
    raise TypeError('page info must be of type PageInfo.')
  
  return get_db_phrases(page_info)