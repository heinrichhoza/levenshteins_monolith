from dao.mysql_utils import get_cursor, MySQLUser
from exceptions.http_base import BadRequestException
from models.lm import Phrase, Word, Job, Status, STATUS_LOOKUP, JobStats
from util.infrastructure.response_list_modifiers import PageInfo, default_page_info

def get_word_by_content(word:str) -> Word:
  query = 'SELECT id FROM words WHERE word = %s;'
  args = (word, )
  
  result = None
  with get_cursor() as cursor:
    ct = cursor.get_cursor().execute(query, args)
    if ct == 1:
      result = Word(cursor.get_cursor().fetchone()['id'], word)
  
  return result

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
    
    where_clause += '\n  AND word LIKE %s'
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

def save_word(word:Word) -> Word:
  existing_word = get_word_by_content(word.word)
  if existing_word is not None:
    return existing_word
  
  query = 'INSERT INTO words (word) VALUES (%s);'
  args = (word.word, )
  
  result = None
  with get_cursor() as cursor:
    cursor.get_cursor().execute(query, args)
    
    query = 'SELECT LAST_INSERT_ID() AS id;'
    args  = tuple()
    cursor.get_cursor().execute(query, args)
    word_id = cursor.get_cursor().fetchone()
    result = Word(word_id['id'], word.word)
  
  return result

def get_phrase_by_id(phrase_id:int, include_words:bool = True) -> Phrase:
  grievances = []
  
  if not isinstance(phrase_id, int):
    grievances.append('a phrase id must be an integer.')
  
  if not isinstance(include_words, bool):
    grievances.append('the "include words" flag must be a boolean.')
  
  if len(grievances) > 0:
    raise TypeError('\n'.join(grievances))
  
  phrases, phrase_ct = get_phrases(target_phrase=phrase_id, calculated_only=False,source_phrase=None, source_distance=None, include_words=include_words, page_info=PageInfo(page_number=1, page_size=None))
  
  if phrase_ct == 0:
    return None
  
  if phrase_ct > 1:
    raise ValueError(f'found {phrase_ct} phrases with id {phrase_id}.')
  
  return phrases[0]

def get_phrase_by_words(words:list[Word]) -> Phrase:
  if not isinstance(words, (tuple, list)):
    raise TypeError('words must be a list or tuple of Words.')
  
  if len(words) < 1:
    raise ValueError('a phrase must have at least one word.')
  
  args = []
  
  select_clause = 'SELECT phrase_id'
  from_clause   = 'FROM phrases_words'
  
  id_filled_words = []
  word_predicates = []
  idx = 0
  for word in words:
    if not isinstance(word, Word):
      raise TypeError('words must be a list or tuple of Words.')
    
    if word.id is None:
      word = get_word_by_content(word.word)
      if word is None:
        return None
      
      id_filled_words.append(word)
    
    word_predicates.append('phrase_id IN (SELECT phrase_id FROM phrases_words WHERE word_id = %s and idx = %s)')
    args.append(word.id)
    args.append(idx)
    
    idx += 1
  
  where_clause  = None if len(word_predicates) == 0 else 'WHERE %s' % ('\n  AND '.join(word_predicates), )
  group_clause  = 'GROUP BY phrase_id'
  having_clause = 'HAVING MAX(idx) = %s'
  args.append(idx - 1)
  
  clauses   = [select_clause, from_clause, where_clause, group_clause, having_clause]
  query     = '%s;' % ('\n'.join(clauses), )
  args      = tuple(args)
  phrase_id = None
  with get_cursor() as cursor:
    ct = cursor.get_cursor().execute(query, args)
    if ct > 0:
      phrase_id = cursor.get_cursor().fetchone()['phrase_id']
  
  if phrase_id is None:
    return None
  
  phrase = get_phrase_by_id(phrase_id=phrase_id, include_words=False)
  
  if phrase is None:
    return None
  
  phrase = Phrase(phrase.id, words, phrase.max_calculated_distance, phrase.similar_phrases)
  return phrase

def get_phrases(target_phrase:[Phrase, int] = None, calculated_only:bool = True, source_phrase:[Phrase, int] = None, source_distance:int = None, filter_word:[Word, int] = None, include_words:bool = False, page_info:PageInfo = default_page_info) -> tuple[list[Phrase], int]:
  """
  :param [Phrase, int] target_phrase: the phrase to search for; if None, this method will return all phrases that meet the other search criteria.
  :type target_phrase: [Phrase, int] if target_phrase is a Phrase, this function will return the phrase with its id.
  :param calculated_only: if True, this function will only return phrases with a max_calculated_distance that's greater than 0.  if source_phrase is set, it's most useful to set this to False.
  :type calculated_only: bool
  :param source_phrase: if this isn't None, the function will only return phrases whose distances from this phrase have been calculated.
  :type source_phrase: [Phrase, int] if source_phrase is a Phrase, this function will use its id.
  :param source_distance: if this and source_phrase aren't None, the function will only return phrases whose distances from the source_phrase are target_distance.
  :type source_distance: int
  :param filter_word: either a Word or the id of a word that returned phrases must include.
  :type filter_word: Word or int
  :param include_words: if true, The function will populate the resulting phrases' word lists; otherwise, the word lists will be
  :type include_words: bool
  :param page_info: what page of results to get; see the PageInfo constructor for details on how to build this.
  :type page_info: PageInfo
  :return: a (possibly empty) list of Phrase(s) that match the criteria specified by the parameters.
  """
  
  phrase_id = None
  if isinstance(target_phrase, int):
    phrase_id = target_phrase
  elif isinstance(target_phrase, Phrase):
    phrase_id = target_phrase.id
  elif isinstance(target_phrase, (list, set, tuple)):
    phrase_id = list()
    
    for phrase in target_phrase:
      if isinstance(phrase, int):
        phrase_id.append(phrase)
      elif isinstance(phrase, Phrase):
        phrase_id.append(phrase.id)
    
    if len(phrase_id) == 0:
      phrase_id = 'a bad id'
  elif phrase_id is not None:
    phrase_id = 'a bad id'
  
  source_phrase_id = None
  if isinstance(source_phrase, int):
    source_phrase_id = source_phrase
  elif isinstance(source_phrase, Phrase):
    source_phrase_id = source_phrase.id
  
  filter_word_id = None
  if isinstance(filter_word, int):
    filter_word_id = filter_word
  elif isinstance(filter_word, Word):
    filter_word_id = filter_word.id
  
  if page_info is None:
    page_info = default_page_info
  
  grievances = []
  
  if phrase_id is not None and not isinstance(phrase_id, (int, list)):
    grievances.append('a phrase must be a Phrase, an integer (a phrase id) or a list, set or tuple of Phrases and/or integers.')
  
  if not isinstance(calculated_only, bool):
    grievances.append('the "calculated only" flag must be a boolean.')
  
  if source_phrase_id is not None and not isinstance(source_phrase_id, int):
    grievances.append('a source phrase must be None (don\'t filter), an integer (a phrase id) or a Phrase.')
  
  if source_distance is not None and not isinstance(source_distance, int):
    grievances.append('the target distance must be None or an integer.')
  
  if filter_word_id is not None and not isinstance(filter_word_id, int):
    grievances.append('a filter word must be a Word or an integer (a Word id).')
  
  if not isinstance(include_words, bool):
    grievances.append('the "include words" flag must be a boolean.')
  
  if not isinstance(page_info, PageInfo):
    grievances.append('page info must be a PageInfo.')
  
  if len(grievances) > 0:
    raise TypeError('\n'.join(grievances))
  
  args = []
  
  select_clause    = f'SELECT\n{_get_phrase_select_fields(include_words)}'
  
  from_clause      = 'FROM phrases AS p'
  
  if source_phrase_id is not None:
    from_clause += '\n  INNER JOIN distances AS d ON target_phrase_id = p.id'
  
  if include_words:
    word_table = 'p.id'
    if source_phrase_id is not None:
      word_table = 'd.target_phrase_id'
    from_clause   += f'\n  INNER JOIN phrases_words AS p_w ON p_w.phrase_id = {word_table}\n' \
                        '    INNER JOIN words AS w ON w.id = p_w.word_id'
  where_predicates = []
  if isinstance(phrase_id, int):
    where_predicates.append('p.id = %s')
    args.append(phrase_id)
  elif isinstance(phrase_id, list):
    where_predicates.append(f'p.id IN ({", ".join(["%s"] * len(phrase_id))})')
    args.extend(phrase_id)
  
  if calculated_only:
    where_predicates.append('p.max_calculated_distance > 0')
  
  if source_phrase_id is not None and source_distance is not None:
    where_predicates.append('d.source_phrase_id = %s')
    args.append(source_phrase_id)
    where_predicates.append('d.distance = %s')
    args.append(source_distance)
  
  if filter_word_id is not None:
    where_predicates.append('p.id IN (SELECT DISTINCT p.id FROM phrases AS p INNER JOIN phrases_words AS p_w ON p_w.phrase_id = p.id AND p_w.word_id = %s)')
    args.append(filter_word_id)
  
  where_clause = ''
  if len(where_predicates) > 0:
    where_clause = 'WHERE\n  %s' % ('\n  AND '.join(where_predicates), )
  
  group_by_clause = 'GROUP BY p.id'
  
  order_clause     = 'ORDER BY '
  if include_words:
    order_clause  += 'full_phrase ASC, '
  order_clause += 'p.id ASC'
  
  limit_clause     = str(page_info)
  
  clauses = [select_clause, from_clause]
  
  if len(where_clause) > 0:
    clauses.append(where_clause)
  
  clauses.append(group_by_clause)
  clauses.append(order_clause)
  
  if len(limit_clause) > 0:
    clauses.append(limit_clause)
  
  query   = '%s;' % ('\n'.join(clauses), )
  args    = tuple(args)
  phrases = []
  
  with get_cursor() as cursor:
    ct = cursor.get_cursor().execute(query, args)
    for i in range(ct):
      dbp = cursor.get_cursor().fetchone()
      
      phrase_id = dbp['phrase_id']
      
      words = None
      full_phrase = None
      if include_words:
        words = _parse_words(dbp['words_with_ids'])
        full_phrase = dbp['full_phrase']
      
      phrases.append(Phrase(phrase_id, words, dbp['max_calculated_distance'], None, full_phrase))
  
  select_clause   = 'SELECT p.id AS phrase_id'
  group_by_clause = 'GROUP BY phrase_id'
  
  clauses = [select_clause, from_clause]
  
  if len(where_clause) > 0:
    clauses.append(where_clause)
  
  clauses.append(group_by_clause)
  
  query = '%s;' % ('\n'.join(clauses), )
  phrase_ct = None
  with get_cursor() as cursor:
    phrase_ct = cursor.get_cursor().execute(query, args)
  
  return phrases, phrase_ct

def _get_phrase_select_fields(include_words:bool) -> str:
  result =           '  p.id AS phrase_id,\n' \
                     '  p.max_calculated_distance AS max_calculated_distance'
  if include_words:
    result += ',\n  GROUP_CONCAT(w.word ORDER BY p_w.idx SEPARATOR " ") AS full_phrase,\n' \
                 '  GROUP_CONCAT(CONCAT(w.id, " ", w.word) ORDER BY p_w.idx SEPARATOR " ") AS words_with_ids'
  
  return result

def _parse_words(words_with_ids:str) -> list[Word]:
  words = []
  
  db_words = words_with_ids.split(' ')
  for j in range(0, len(db_words), 2):
    words.append(Word(int(db_words[j]), db_words[j + 1]))
  
  return words

def save_phrase(phrase:Phrase, distances_ignore_spaces:bool = False) -> Phrase:
  if not isinstance(phrase, Phrase):
    raise TypeError('a phrase must be a Phrase.')
  
  new_phrase = None
  if phrase.id is None:
    if phrase.words is None:
      raise ValueError('a new phrase must have at least one word.')
    
    new_phrase = get_phrase_by_words(phrase.words)
    if new_phrase is None:
      new_phrase = _insert_phrase(phrase)
  else:
    new_phrase = _update_phrase(phrase, distances_ignore_spaces)
  
  return new_phrase

def _insert_phrase(phrase:Phrase) -> Phrase:
  query = 'INSERT INTO phrases (max_calculated_distance)\nVALUES (%s);'
  
  max_calculated_distance = 0
  if phrase.similar_phrases is not None and len(phrase.similar_phrases.keys()) > 0:
    max_calculated_distance = phrase.max_calculated_distance
  args = (max_calculated_distance, )
  
  result = None
  with get_cursor() as cursor:
    cursor.get_cursor().execute(query, args)
    query = 'SELECT LAST_INSERT_ID() AS id;'
    args = tuple()
    cursor.get_cursor().execute(query, args)
    phrase_id = cursor.get_cursor().fetchone()['id']
    result = Phrase(phrase_id, phrase.words, max_calculated_distance, phrase.similar_phrases)
  
  query = 'INSERT INTO phrases_words (phrase_id, word_id, idx)\nVALUES'
  args = []
  
  idx = 0
  for word in phrase.words:
    if word.id is None:
      word = save_word(word)
    
    query += '\n  (%s, %s, %s),'
    args += [result.id, word.id, idx]
    idx += 1
  
  query = f'{query[:-1]};'
  args = tuple(args)
  with get_cursor() as cursor:
    cursor.get_cursor().execute(query, args)
  
  if max_calculated_distance == 0:
    return result
  
  return update_distances(result)

def _update_phrase(phrase:Phrase, distances_ignore_spaces:bool) -> Phrase:
  result_phrase = Phrase(phrase.id, phrase.words, phrase.max_calculated_distance, phrase.similar_phrases)
  
  if phrase.max_calculated_distance is None or phrase.similar_phrases is None:
    return result_phrase
  
  old_phrase = get_phrase_by_id(phrase_id=phrase.id, include_words=False)
  new_max_calculated_distance = None
  if old_phrase.max_calculated_distance is None:
    new_max_calculated_distance = phrase.max_calculated_distance
  elif phrase.max_calculated_distance is None:
    new_max_calculated_distance = old_phrase.max_calculated_distance
  else:
    new_max_calculated_distance = max(phrase.max_calculated_distance, old_phrase.max_calculated_distance)
  
  if new_max_calculated_distance is None or new_max_calculated_distance <= old_phrase.max_calculated_distance:
    return result_phrase
  
  query = 'UPDATE phrases SET max_calculated_distance = %s WHERE id = %s;'
  args = (new_max_calculated_distance, phrase.id)
  with get_cursor(MySQLUser.USER_ADMIN) as cursor:
    cursor.get_cursor().execute(query, args)
  
  return update_distances(phrase)

def update_distances(phrase:Phrase) -> Phrase:
  result_phrase = Phrase(phrase.id, phrase.words, phrase.max_calculated_distance, phrase.similar_phrases)
  if phrase.similar_phrases is None:
    return result_phrase
  
  query = 'DELETE FROM distances WHERE source_phrase_id = %s;'
  args = (phrase.id, )
  with get_cursor(MySQLUser.USER_ADMIN) as cursor:
    cursor.get_cursor().execute(query, args)
  
  fields = []
  args = []
  for distance in phrase.similar_phrases:
    for target_phrase in phrase.similar_phrases[distance]:
      fields.append('(%s, %s, %s)')
      args.extend([phrase.id, target_phrase.id, distance])
  
  if len(fields) == 0:
    return result_phrase
  
  fields = ',\n  '.join(fields)
  query = f'INSERT INTO distances (source_phrase_id, target_phrase_id, distance)\nVALUES\n  {fields};'
  args = tuple(args)
  
  with get_cursor(MySQLUser.USER_ADMIN) as cursor:
    cursor.get_cursor().execute(query, args)
  
  return result_phrase

def get_jobs(status:Status = None, phrase:[Phrase, int] = None, minimum_request_distance:int = None, include_words:bool = False, page_info:PageInfo = PageInfo(1, None)) -> tuple[list[Job], int]:
  if page_info is None:
    page_info = PageInfo(1, None)
  
  phrase_id = None
  if isinstance(phrase, int):
    phrase_id = phrase
  elif isinstance(phrase, Phrase):
    phrase_id = phrase.id
  
  grievances = []
  
  if status is not None and not isinstance(status, Status):
    grievances.append('a status must be a Status.')
  
  if phrase is not None and phrase_id is not None and not isinstance(phrase_id, int):
    grievances.append('a phrase must be a Phrase or an integer.')
  
  if minimum_request_distance is not None and not isinstance(minimum_request_distance, int):
    grievances.append('a minimum request distance must be an integer.')
  
  if not isinstance(include_words, bool):
    grievances.append('the "include words" flag must be a boolean.')
  
  if not isinstance(page_info, PageInfo):
    grievances.append('page_info must be a PageInfo.')
  
  if len(grievances) > 0:
    raise TypeError('\n'.join(grievances))
  
  args = []
  
  select_clause   = 'SELECT\n' \
                    '  j.id AS job_id,\n' \
                    '  j.requested_distance AS requested_distance,\n' \
                    '  j.status_id AS status_id,\n' \
                    '  j.phrase_id AS phrase_id,\n' \
                    '  j.calculation_runtime AS calculation_runtime,\n' \
                    '  j.storage_runtime AS storage_runtime,\n' \
                    '  j.total_runtime AS total_runtime'
  from_clause     = 'FROM jobs AS j\n' \
                    '  INNER JOIN phrases AS p ON p.id = j.phrase_id'
  
  where_predicates = []
  
  if status is not None:
    where_predicates.append('j.status_id = %s')
    args.append(status.status_id)
  
  if phrase_id is not None:
    where_predicates.append('j.phrase_id = %s')
    args.append(phrase_id)
  
  if minimum_request_distance is not None:
    where_predicates.append('j.requested_distance >= %s')
    args.append(minimum_request_distance)
  
  where_clause = ''
  if len(where_predicates) > 0:
    line_end = '\n'
    where_clause = f'WHERE\n  {f"{line_end}  AND ".join(where_predicates)}'
  
  order_by_clause = 'ORDER BY j.status_id ASC, j.requested_distance ASC, j.id ASC'
  
  limit_clause = str(page_info)
  
  clauses = [select_clause, from_clause]
  
  if len(where_clause) > 0:
    clauses.append(where_clause)
  
  clauses.append(order_by_clause)
  if len(limit_clause) > 0:
    clauses.append(limit_clause)
  
  query      = '%s;' % ('\n'.join(clauses), )
  args       = tuple(args)
  phrase_ids = set()
  jobs       = dict() # by phrase id
  result     = []
  with get_cursor() as cursor:
    ct = cursor.get_cursor().execute(query, args)
    for i in range(ct):
      db_job    = cursor.get_cursor().fetchone()
      phrase_id = db_job['phrase_id']
      job       = Job(db_job['job_id'], None, db_job['requested_distance'], STATUS_LOOKUP[db_job['status_id']], db_job['calculation_runtime'], db_job['storage_runtime'], db_job['total_runtime'])
      
      if phrase_id not in jobs:
        jobs[phrase_id] = set()
      
      phrase_ids.add(phrase_id)
      jobs[phrase_id].add(job)
      
      result.append(job)
  
  job_ct = 0
  if len(phrase_ids) > 0:
    phrases, phrase_ct = get_phrases(target_phrase=phrase_ids, include_words=include_words)
    for phrase in phrases:
      for job in jobs[phrase.id]:
        job.phrase = phrase
  
    select_clause = 'SELECT COUNT(j.id) AS job_ct'
    
    clauses = [select_clause, from_clause]
    if len(where_clause) > 0:
      clauses.append(where_clause)
    
    query  = '\n'.join(clauses)
    with get_cursor() as cursor:
      ct        = cursor.get_cursor().execute(query, args)
      db_result = cursor.get_cursor().fetchone()
      job_ct    = db_result['job_ct']
  
  return result, job_ct

def save_job(job:Job) -> Job:
  if not isinstance(job, Job):
    raise TypeError('a job must be a Job.')
  
  if job.id is None and job.phrase is None:
    raise ValueError('a job must have a phrase.')
  
  if job.phrase is not None:
    new_phrase = get_phrase_by_words(job.phrase.words)
    if new_phrase is None:
      job.phrase = save_phrase(job.phrase)
    else:
      job.phrase = new_phrase
  
  if job.id is None:
    return _insert_job(job)
  else:
    return _update_job(job)

def _insert_job(job:Job) -> Job:
  query = 'INSERT INTO jobs (phrase_id, requested_distance) VALUES (%s, %s);'
  args = (job.phrase.id, job.requested_distance)
  
  job_id = None
  with get_cursor() as cursor:
    cursor.get_cursor().execute(query, args)
    
    query  = 'SELECT LAST_INSERT_ID() AS id;'
    args   = ()
    cursor.get_cursor().execute(query, args)
    
    job_id = cursor.get_cursor().fetchone()['id']
  
  return Job(job_id, job.phrase, job.requested_distance, job.status)

def _update_job(job:Job) -> Job:
  if job.id is None:
    raise ValueError('a job id is required to update a job.')
  
  fields = []
  args   = []
  
  if job.status is not None:
    fields.append('status_id')
    args.append(job.status.status_id)
  
  if job.calculation_runtime is not None:
    fields.append('calculation_runtime')
    args.append(job.calculation_runtime)
  
  if job.storage_runtime is not None:
    fields.append('storage_runtime')
    args.append(job.storage_runtime)
  
  if job.total_runtime is not None:
    fields.append('total_runtime')
    args.append(job.total_runtime)
  
  args.append(job.id)
  if len(fields) == 0:
    raise ValueError('only status and runtime can be updated, and at least one must be updated.')
  
  fields = ',\n  '.join(f'{field} = %s' for field in fields)
  query = 'UPDATE jobs\n' \
          'SET\n' \
         f'  {fields}\n' \
          'WHERE id = %s;'
  args = tuple(args)
  
  with get_cursor(MySQLUser.USER_ADMIN) as cursor:
    cursor.get_cursor().execute(query, args)
  
  return Job(job.id, job.phrase, job.requested_distance, job.status, job.calculation_runtime, job.storage_runtime, job.total_runtime)

def get_max_requested_distance(status:Status = None) -> int:
  query = 'SELECT MAX(requested_distance) AS max\n' \
          'FROM jobs'
  args = []
  
  if status is not None:
    query += '\nWHERE status_id = %s'
    args.append(status.status_id)
  
  query = f'{query};'
  args = tuple(args)
  max_requested_distance = None
  with get_cursor() as cursor:
    cursor.get_cursor().execute(query, args)
    max_requested_distance = cursor.get_cursor().fetchone()['max']
  
  return max_requested_distance

def get_max_requested_phrase_length(status:Status = None, requested_distance:int = None) -> int:
  if requested_distance is not None and not isinstance(requested_distance, int):
    raise TypeError('a requested distance must be an integer.')
  
  args = []
  
  query = 'SELECT MAX(lengths.phrase_length) AS max\n' \
          'FROM\n' \
          '(\n' \
          '  SELECT (SUM(CHAR_LENGTH(w.word)) + COUNT(w.id) - 1) AS phrase_length\n' \
          '  FROM jobs AS j\n' \
          '    INNER JOIN phrases AS p ON j.phrase_id = p.id\n' \
          '      INNER JOIN phrases_words AS p_w ON p_w.phrase_id = p.id\n' \
          '        INNER JOIN words AS w ON w.id = p_w.word_id\n' \
  
  where_clauses = []
  
  if status is not None:
    where_clauses.append('j.status_id = %s')
    args.append(status.status_id)
  
  if requested_distance is not None:
    where_clauses.append('j.requested_distance = %s\n')
    args.append(requested_distance)
  
  if len(where_clauses) > 0:
    query += f'  WHERE {" AND ".join(where_clauses)}\n'
  
  query += '  GROUP BY j.id\n' \
           ') AS lengths;'
  
  args = tuple(args)
  max_phrase_length = None
  with get_cursor(MySQLUser.USER) as cursor:
    cursor.get_cursor().execute(query, args)
    max_phrase_length = cursor.get_cursor().fetchone()['max']
  
  return int(max_phrase_length)

def get_completed_job_stats(requested_distance:int = None, phrase_length:int = None) -> JobStats:
  grievances = []
  
  if requested_distance is not None and not isinstance(requested_distance, int):
    grievances.append('a requested distance must be an integer.')
  
  if phrase_length is not None and not isinstance(phrase_length, int):
    grievances.append('a phrase length must be an integer.')
  
  if len(grievances) > 0:
    raise TypeError('\n'.join(grievances))
  
  where_args = []
  where_predicates = ['status_id = 2']
  
  if requested_distance is not None:
    where_predicates.append('requested_distance = %s')
    where_args.append(requested_distance)
  
  if phrase_length is not None:
    where_predicates.append \
    (
      'phrase_id IN\n'
      '(\n'
      '  SELECT DISTINCT p.id\n'
      '  FROM phrases AS p\n'
      '    INNER JOIN phrases_words AS p_w ON p_w.phrase_id = p.id\n'
      '      INNER JOIN words AS w ON w.id = p_w.word_id\n'
      '  GROUP BY phrase_id\n'
      '  HAVING (SUM(CHAR_LENGTH(w.word)) + COUNT(w.id) - 1) = %s'
      ')'
    )
    where_args.append(phrase_length)
  
  where_clause = 'WHERE\n  %s' % ('\n  AND '.join(where_predicates))
  
  query = f'SELECT COUNT(id) AS ct FROM jobs {where_clause};'
  args  = tuple(where_args)
  num_completed_jobs = None
  with get_cursor(MySQLUser.USER) as cursor:
    cursor.get_cursor().execute(query, args)
    num_completed_jobs = cursor.get_cursor().fetchone()['ct']
  
  if num_completed_jobs <= 0:
    return None
  
  select_clause = 'SELECT\n' \
                  '  COUNT(id) AS job_count,\n' \
                  '  (SUM(calculation_runtime)/COUNT(id)) AS average_calculation_time,\n' \
                  '  (SUM(storage_runtime)/COUNT(id)) AS average_storage_time,\n' \
                  '  (SUM(total_runtime)/COUNT(id)) AS average_total_runtime'
  from_clause   = 'FROM jobs'
  
  query  = '%s;' % ('\n'.join((select_clause, from_clause, where_clause)), )
  args   = tuple(where_args)
  result = None
  with get_cursor(MySQLUser.USER) as cursor:
    cursor.get_cursor().execute(query, args)
    db_result = cursor.get_cursor().fetchone()
    result = JobStats(requested_distance, phrase_length, db_result['job_count'], db_result['average_calculation_time'], db_result['average_storage_time'], db_result['average_total_runtime'])
  
  return result