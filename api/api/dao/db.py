from dao.mysql_utils import get_cursor
from models.phrase import Phrase, Word
from util.infrastructure.response_list_modifiers import PageInfo, default_page_info, FilterInfo

def get_words(word_part:str = None, include_unmatchable_words:bool = False, page_info:PageInfo = default_page_info) -> list[Word]:
  grievances = []
  
  if word_part is not None and not isinstance(word_part, str):
    grievances.append('a part of a word must be a string.')
  
  if not isinstance(include_unmatchable_words, bool):
    grievances.append('the "include unmatchable words" flag must be a boolean.')
  
  if not isinstance(page_info, PageInfo):
    grievances.append('a page must be a PageInfo.')
  
  if len(grievances) > 0:
    raise TypeError('\n'.join(grievances))
  
  args  = list()
  
  query = 'SELECT id, word\n' \
          'FROM words\n' \
          'WHERE matchable = %s\n'
  args.append(not include_unmatchable_words)
  
  if word_part is not None:
    if not word_part.startswith('%'):
      word_part = f'%{word_part}'
    
    if not word_part.endswith('%'):
      word_part = f'{word_part}%'
    
    query += '  AND word_part LIKE %s\n'
    args.append(word_part)
  
  query += 'ORDER BY word%s;' \
             % (str(page_info), )
  
  args = tuple(args)
  
  result = []
  with get_cursor() as cursor:
    ct = cursor.get_cursor().execute(query, args)
    for i in range(ct):
      db_word = cursor.get_cursor().fetchone()
      result.append(Word(db_word['id'], db_word['word']))
  
  return result

def get_word_ct(include_unmatchable_words:bool = False) -> int:
  if not isinstance(include_unmatchable_words, bool):
    raise TypeError('the "include unmatchable words" flag must be a boolean.')
  
  query = 'SELECT word\n' \
          'FROM words\n' \
          'WHERE matchable = %s;'
  
  args = ((not include_unmatchable_words),)
  
  result = None
  with get_cursor() as cursor:
    result = cursor.get_cursor().execute(query, args)
  
  return result



def get_phrases(page_info:PageInfo) -> list[Phrase]:
  if not isinstance(page_info, PageInfo):
    raise TypeError('page info must be a PageInfo.')
  
  query = 'SELECT\n' \
          '  p.id AS phrase_id,\n' \
          '  max_calculated_distance,\n' \
          '  w.id AS word_id,\n' \
          '  w.word AS word\n' \
          'FROM phrases AS p\n' \
          '  INNER JOIN phrases_words AS p_w ON p_w.phrase_id = p.id\n' \
          '    INNER JOIN words AS w ON w.id = p_w.word_id\n' \
          'ORDER BY p.id ASC, p_w.idx ASC%s;' % (str(page_info), )
  args = tuple()
  
  result = []
  with get_cursor() as cursor:
    ct = cursor.get_cursor().execute(query, args)
    phrase = None
    for i in range(ct):
      dbp = cursor.get_cursor().fetchone()
      
      phrase_id = dbp['id']
      if phrase is None or phrase_id != phrase.id:
        if phrase is not None:
          result.append(phrase)
        
        phrase = Phrase(phrase_id, list(), dbp['max_calculated_distance'], None)
      
      phrase.words.append(Word(dbp['word_id'], dbp['word']))
    
    if phrase is not None:
      result.append(phrase)
  
  return result

def get_phrase_ct() -> int:
  query = 'SELECT id FROM phrases;'
  args = tuple()
  
  result = None
  with get_cursor() as cursor:
    result = cursor.get_cursor().execute(query, args)
  
  return result

def _get_phrases_where_and_args(phrase_filter:FilterInfo) -> tuple[str, tuple]:
  pass