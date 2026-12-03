from models.http import FormParams

from typing import Union

def parse_word_or_id(raw_text:str) -> Union[str, int]:
  result = raw_text
  try:
    result = float(result)
  except ValueError:
    return raw_text
  
  return int(result)

class GetPhraseQueryParams(FormParams):
  FILTER_WORD = 'filter_word', False, parse_word_or_id, 'a string or integer', 'a string integer', None, 'if included, only phrases containing this word will be returned.'
  MAX_SIMILAR_PHRASES_PER_DISTANCE = 'max_similar_phrases_per_distance', False, int, 'integer', 'an integer', None, 'the maximum number of similar phrases to get for each distance; 0 gets none, and if omitted, no similar phrases will be returned.'