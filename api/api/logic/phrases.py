from dao.db import get_phrases as get_db_phrases, get_phrase_ct as get_db_phrase_ct
from util.infrastructure.response_list_modifiers import PageInfo

def get_phrases(page_info:PageInfo) -> list[str]:
  return get_db_phrases(page_info), get_db_phrase_ct()