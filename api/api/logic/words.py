from dao.db import get_words as get_db_words

def get_words(include_unmatchable_words:bool = False) -> list[str]:
  return get_db_words(include_unmatchable_words=include_unmatchable_words)