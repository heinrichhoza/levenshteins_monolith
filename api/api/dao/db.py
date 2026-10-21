from dao.mysql_utils import get_cursor
from models.phrase import Phrase, Word
from util.infrastructure.response_list_modifiers import PageInfo, default_page_info

def get_words(word_part:str = None, include_unmatchable_words:bool = False, page_info:PageInfo = default_page_info) -> tuple[list[Word], int]:
  if page_info is None:
    page_info = default_page_info
  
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
  
  select_clause = 'SELECT id, word'
  from_clause   = 'FROM words'
  
  where_clause  = 'WHERE matchable = %s'
  args.append(not include_unmatchable_words)
  
  if word_part is not None:
    if not word_part.startswith('%'):
      word_part = f'%{word_part}'
    
    if not word_part.endswith('%'):
      word_part = f'{word_part}%'
    
    where_clause += '\n  AND word_part LIKE %s'
    args.append(word_part)
  
  order_query = 'ORDER BY word'
  limit_query = str(page_info)
  
  clauses = [select_clause, from_clause, where_clause, order_query]
  if len(limit_query) > 0:
    clauses.append(limit_query)
  
  query = '\n'.join(clauses)
  args  = tuple(args)
  words = []
  with get_cursor() as cursor:
    ct = cursor.get_cursor().execute(query, args)
    for i in range(ct):
      db_word = cursor.get_cursor().fetchone()
      words.append(Word(db_word['id'], db_word['word']))
  
  select_clause = 'SELECT id'
  
  query = '\n'.join([select_clause, from_clause, where_clause])
  word_ct = None
  with get_cursor() as cursor:
    word_ct = cursor.get_cursor().execute(query, args)
  
  return words, word_ct

def get_phrases(page_info:PageInfo) -> tuple[list[Phrase], int]:
  if page_info is None:
    page_info = default_page_info
  
  if not isinstance(page_info, PageInfo):
    raise TypeError('page info must be a PageInfo.')
  
  select_clause = 'SELECT\n' \
                  '  p.id AS phrase_id,\n' \
                  '  max_calculated_distance,\n' \
                  '  w.id AS word_id,\n' \
                  '  w.word AS word\n'
  from_clause   = 'FROM phrases AS p\n' \
                  '  INNER JOIN phrases_words AS p_w ON p_w.phrase_id = p.id\n' \
                  '    INNER JOIN words AS w ON w.id = p_w.word_id\n'
  order_clause  = 'ORDER BY p.id ASC, p_w.idx ASC'
  limit_clause  = str(page_info)
  
  clauses = [select_clause, from_clause, order_clause]
  if len(limit_clause) > 0:
    clauses.append(limit_clause)
  
  query   = '\n'.join(clauses)
  args    = tuple()
  phrases = []
  with get_cursor() as cursor:
    ct = cursor.get_cursor().execute(query, args)
    phrase = None
    for i in range(ct):
      dbp = cursor.get_cursor().fetchone()
      
      phrase_id = dbp['id']
      if phrase is None or phrase_id != phrase.id:
        if phrase is not None:
          phrases.append(phrase)
        
        phrase = Phrase(phrase_id, list(), dbp['max_calculated_distance'], None)
      
      phrase.words.append(Word(dbp['word_id'], dbp['word']))
    
    if phrase is not None:
      phrases.append(phrase)
  
  select_clause = 'SELECT p.id AS phrase_id'
  clauses = [select_clause, from_clause]
  query = '\n'.join(clauses)
  phrase_ct = None
  with get_cursor() as cursor:
    phrase_ct = cursor.get_cursor().execute(query, args)
  
  return phrases, phrase_ct