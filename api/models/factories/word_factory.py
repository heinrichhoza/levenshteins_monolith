from dao.db import get_word_by_content
from models.lm import Word

def build_list_from_raw_text(raw_tokens:str) -> list[Word]:
  tokens = raw_tokens.split(' ')
  words  = list()
  for token in tokens:
    word = get_word_by_content(token)
    if word is None:
      word = Word(None, token)
    
    words.append(word)
  
  return words
