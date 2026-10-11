from dao.mysql_utils import get_cursor, MySQLUser
from util.infrastructure.functions import get_type_name

def get_words(include_unmatchable_words:bool = False) -> list[str]:
  query = 'SELECT word FROM words WHERE matchable = %s ORDER BY word;'
  args = ((not include_unmatchable_words), )
  
  result = []
  with get_cursor() as cursor:
    ct = cursor.get_cursor().execute(query, args)
    for i in range(ct):
      db_word = cursor.get_cursor().fetchone()
      result.append(db_word['word'])
  
  return result