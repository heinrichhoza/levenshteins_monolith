from dao.mysql_utils import get_cursor, MySQLUser
from models.lm import Phrase, Word, Job, Status, statuses_by_id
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
        raise ValueError('can only find a phrase by words using words with IDs.')
      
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
  
  phrases, phrase_ct = get_phrases(phrase_id=phrase_id, include_words=False, page_info=PageInfo(1, None))
  
  if phrase_ct == 0:
    return None
  
  if phrase_ct == 1:
    phrase = Phrase(phrases[0].id, words, phrases[0].max_calculated_distance, phrases[0].similar_phrases)
    return phrase
  
  raise ValueError(f'found {phrase_ct} phrases with id {phrase_id}.')

def get_phrases(phrase_id:int = None, include_words:bool = False, page_info:PageInfo = default_page_info) -> tuple[list[Phrase], int]:
  if page_info is None:
    page_info = default_page_info
  
  grievances = []
  
  if phrase_id is not None and not isinstance(phrase_id, int):
    grievances.append('a phrase id must be an integer.')
  
  if not isinstance(include_words, bool):
    grievances.append('the "include words" flag must be a boolean.')
  
  if not isinstance(page_info, PageInfo):
    grievances.append('page info must be a PageInfo.')
  
  if len(grievances) > 0:
    raise TypeError('\n'.join(grievances))
  
  args = []
  
  select_clause    = 'SELECT\n' \
                     '  p.id AS phrase_id,\n' \
                     '  p.max_calculated_distance AS max_calculated_distance'
  if include_words:
    select_clause += ',\n  w.id AS word_id,\n' \
                        '  w.word AS word'
  
  from_clause      = 'FROM phrases AS p'
  if include_words:
    from_clause   += '\n  INNER JOIN phrases_words AS p_w ON p_w.phrase_id = p.id\n' \
                       '    INNER JOIN words AS w ON w.id = p_w.word_id'
  
  where_clause     = ''
  if phrase_id is not None:
    where_clause   = 'WHERE p.id = %s'
    args.append(phrase_id)
  
  order_clause     = 'ORDER BY p.id ASC'
  if include_words:
    order_clause  += ', p_w.idx ASC'
  limit_clause     = str(page_info)
  
  clauses = [select_clause, from_clause]
  
  if len(where_clause) > 0:
    clauses.append(where_clause)
  
  clauses.append(order_clause)
  
  if len(limit_clause) > 0:
    clauses.append(limit_clause)
  
  query   = '%s;' % ('\n'.join(clauses), )
  args    = tuple(args)
  phrases = []
  
  with get_cursor() as cursor:
    ct = cursor.get_cursor().execute(query, args)
    phrase = None
    words  = []
    for i in range(ct):
      dbp = cursor.get_cursor().fetchone()
      
      phrase_id = dbp['phrase_id']
      if phrase is None or phrase_id != phrase.id:
        if include_words and phrase is not None:
          phrase.words = tuple(words)
        
        phrase = Phrase(phrase_id, list(), dbp['max_calculated_distance'], None)
        phrases.append(phrase)
      
      if include_words:
        words.append(Word(dbp['word_id'], dbp['word']))
        phrase.full_phrase = '%s%s%s' % (phrase.full_phrase, ' ' if len(phrase.full_phrase) > 0 else '', dbp['word'])
  
  if include_words:
    phrases[-1].words = tuple(words)
  
  select_clause = 'SELECT p.id AS phrase_id'
  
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
  query = 'INSERT INTO phrases (max_calculated_distance)\nVALUES (0);'
  args  = tuple()
  
  result = None
  with get_cursor() as cursor:
    cursor.get_cursor().execute(query, args)
    query = 'SELECT LAST_INSERT_ID() AS id;'
    cursor.get_cursor().execute(query, args)
    phrase_id = cursor.get_cursor().fetchone()['id']
    result = Phrase(phrase_id, phrase.words, None, None)
  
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
  
  return result

def _update_phrase(phrase:Phrase, distances_ignore_spaces:bool) -> Phrase:
  result_phrase = Phrase(phrase.id, phrase.words, phrase.max_calculated_distance, phrase.similar_phrases)
  
  if phrase.max_calculated_distance is None or phrase.similar_phrases is None:
    return result_phrase
  
  old_phrase = get_phrases(phrase_id=phrase.id, include_words=False, page_info=PageInfo(1, None))[0][0]
  new_max_calculated_distance = None
  if old_phrase.max_calculated_distance is None:
    new_max_calculated_distance = phrase.max_calculated_distance
  elif phrase.max_calculated_distance is None:
    new_max_calculated_distance = old_phrase.max_calculated_distance
  else:
    max(phrase.max_calculated_distance, old_phrase.max_calculated_distance)
  
  if new_max_calculated_distance is None or new_max_calculated_distance <= old_phrase.max_calculated_distance:
    return result_phrase
  
  query = 'UPDATE phrases SET max_calculated_distance = %s WHERE phrase_id = %s;'
  args = (new_max_calculated_distance, phrase.id)
  with get_cursor() as cursor:
    cursor.get_cursor().execute(query, args)
  
  query = 'DELETE FROM distances WHERE source_phrase_id = %s OR target_phrase_id = %s;'
  args = (phrase.id, phrase.id)
  with get_cursor(MySQLUser.USER_ADMIN) as cursor:
    cursor.get_cursor().execute(query, args)
  
  fields = []
  args = []
  for distance in phrase.similar_phrases:
    for target_phrase in phrase.similar_phrases[distance]:
      fields.append('(%s, %s, %s)')
      args.extend([phrase.id, target_phrase.id, distance])
      fields.append('(%s, %s, %s)')
      args.extend([target_phrase.id, phrase.id, distance])
  
  if len(fields) == 0:
    return result_phrase
  
  fields = ',\n  '.join(fields)
  query = f'INSERT INTO distances (source_id, target_id, distance)\nVALUES\n  {fields};'
  args = tuple(args)
  
  with get_cursor(MySQLUser.USER_ADMIN) as cursor:
    cursor.get_cursor().execute(query, args)
  
  return result_phrase

def get_jobs(status:Status = None, include_words:bool = False) -> list[Job]:
  grievances = []
  
  if status is not None and not isinstance(status, Status):
    grievances.append('a status must be a Status.')
  
  if not isinstance(include_words, bool):
    grievances.append('the "include words" flag must be a boolean.')
  
  if len(grievances) > 0:
    raise TypeError('\n'.join(grievances))
  
  args = []
  
  select_clause   = 'SELECT\n' \
                    '  j.id AS job_id,\n' \
                    '  j.requested_distance AS requested_distance,\n' \
                    '  j.phrase_id AS phrase_id,\n' \
                    '  j.status_id AS status_id,\n' \
                    '  j.calculation_runtime AS calculation_runtime,\n' \
                    '  j.storage_runtime AS storage_runtime,\n' \
                    '  j.total_runtime AS total_runtime'
  from_clause     = 'FROM jobs AS j'
  order_by_clause = 'ORDER BY j.status_id ASC, j.requested_distance ASC'
  
  clauses = [select_clause, from_clause]
  if status is not None:
    where_clause = 'WHERE j.status_id = %s'
    clauses.append(where_clause)
    args.append(status.status_id)
  
  clauses.append(order_by_clause)
  
  query  = '%s;' % ('\n'.join(clauses), )
  args   = tuple(args)
  result = []
  with get_cursor() as cursor:
    ct = cursor.get_cursor().execute(query, args)
    for i in range(ct):
      db_job = cursor.get_cursor().fetchone()
      phrase = get_phrases(phrase_id=db_job['phrase_id'], include_words=include_words, page_info=PageInfo(1, None))[0][0]
      job = Job(db_job['job_id'], phrase, db_job['requested_distance'], statuses_by_id[db_job['status_id']], db_job['calculation_runtime'], db_job['storage_runtime'], db_job['total_runtime'])
      result.append(job)
  
  return result

def save_job(job:Job) -> Job:
  if not isinstance(job, Job):
    raise TypeError('a job must be a Job.')
  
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