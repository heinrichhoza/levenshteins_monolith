from dao.mysql_utils import get_cursor
from util.infrastructure.response_list_modifiers import PageInfo, default_page_info

def get_words(include_unmatchable_words:bool = False, page:PageInfo = default_page_info) -> list[str]:
  grievances = []
  
  if not isinstance(include_unmatchable_words, bool):
    grievances.append('the "include unmatchable words" flag must be a boolean.')
  
  if not isinstance(page, PageInfo):
    grievances.append('a page must be a PageInfo.')
  
  if len(grievances) > 0:
    raise TypeError('\n'.join(grievances))
  
  query = 'SELECT word\n' \
          'FROM words\n' \
          'WHERE matchable = %s\n' \
          'ORDER BY word%s;' \
            % ('%s', str(page))
  
  args = ((not include_unmatchable_words), )
  
  result = []
  with get_cursor() as cursor:
    ct = cursor.get_cursor().execute(query, args)
    for i in range(ct):
      db_word = cursor.get_cursor().fetchone()
      result.append(db_word['word'])
  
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