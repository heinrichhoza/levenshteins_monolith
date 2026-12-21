from enum import Enum

class Word:
  def __init__(self, word_id:int, word:str):
    self.id = word_id
    self.word = word
  
  def __eq__(self, other):
    return isinstance(other, Word) \
      and self.id == other.id \
      and self.word == other.word
  
  def __ne__(self, other):
    return not self == other
  
  def __hash__(self):
    return hash((self.id, self.word))
  
  def __len__(self):
    return len(self.word)
  
  def __repr__(self):
    return f'Word({str(self)})'
  
  def __str__(self):
    return f'{self.id}. {self.word}'

class PhrasesAtDistance:
  def __init__(self, distance:int, phrases:tuple['Phrase'], total_count:int) -> None:
    self.distance = distance
    self.phrases = phrases
    self.total_count = total_count
  
  def __eq__(self, other) -> bool:
    return isinstance(other, PhrasesAtDistance) \
      and self.distance == other.distance \
      and self.phrases == other.phrases \
      and self.total_count == other.total_count
  
  def __ne__(self, other) -> bool:
    return not self == other
  
  def __hash__(self) -> int:
    return hash((self.distance, self.phrases, self.total_count))
  
  def len(self) -> int:
    return len(self.phrases)

class Phrase:
  def __init__(self, phrase_id:int, words:list[Word], max_calculated_distance:int, similar_phrases:dict[int, set['Phrase']], full_phrase:str = None):
    self.id = phrase_id
    self.words = None if words is None else tuple(words)
    self.full_phrase = None if words is None else (' '.join([word.word for word in words]) if full_phrase is None else full_phrase)
    self.max_calculated_distance = max_calculated_distance
    self.similar_phrases = similar_phrases
  
  def __eq__(self, other):
    return isinstance(other, Phrase) \
      and self.id == other.id \
      and self.words == other.words
  
  def __ne__(self, other):
    return not self == other
  
  def __hash__(self):
    return hash((self.id, self.words))
  
  def __len__(self):
    return len(self.words)
  
  def __repr__(self):
    return f'Phrase({str(self)})'
  
  def __str__(self):
    return f'{self.id}. {self.full_phrase}'

class Status(Enum):
  def __init__(self, status_id:int, status_name:str):
    self.status_id   = status_id
    self.status_name = status_name
  
  def __eq__(self, other):
    return self.status_id == other.status_id
  
  def __ne__(self, other):
    return not self == other
  
  def __hash__(self):
    return self.status_id
  
  def __repr__(self) -> str:
    return str(self)
  
  def __str__(self) -> str:
    return self.status_name
  
  REQUESTED   = 0, 'requested'
  IN_PROGRESS = 1, 'in progress'
  COMPLETED   = 2, 'completed'
  ABANDONED   = 3, 'abandoned'
STATUS_LOOKUP = {status.status_id: status for status in Status} | {status.status_name: status for status in Status}

class Job:
  def __init__(self, job_id:int, phrase:Phrase, requested_distance:int, status:Status = Status.REQUESTED, calculation_runtime:int = None, storage_runtime:int = None, total_runtime:int = None):
    self.id = job_id
    self.phrase = phrase
    self.requested_distance = requested_distance
    self.status = status
    self.calculation_runtime = calculation_runtime
    self.storage_runtime = storage_runtime
    self.total_runtime = total_runtime
  
  def __eq__(self, other):
    return isinstance(other, Job) and self.id == other.id \
      and self.phrase == other.phrase \
      and self.status == other.status \
      and self.requested_distance == other.requested_distance
  
  def __ne__(self, other):
    return not self == other
  
  def __hash__(self):
    return hash((self.id, self.phrase, self.requested_distance, self.status))
  
  def __repr__(self) -> str:
    return f'Job({str(self)})'
  
  def __str__(self) -> str:
    return f'{self.id}. {self.phrase.full_phrase} ({self.phrase.id}) to edit distance {self.requested_distance}'

class JobStats:
  def __init__(self, requested_distance:int, phrase_length:int, job_count:int, average_calculation_time:int, average_storage_time:int, average_total_runtime:int) -> None:
    self.requested_distance = requested_distance
    self.phrase_length = phrase_length
    self.job_count = job_count
    self.average_calculation_time = average_calculation_time
    self.average_storage_time = average_storage_time
    self.average_total_runtime = average_total_runtime
  
  def __repr__(self) -> str:
    return 'JobStats:\n  * %s' % (str(self).replace('\n', '\n  * '))
  
  def __str__(self) -> str:
    return f'requested_distance: {self.requested_distance}\n' \
           f'phrase_length: {self.phrase_length}\n'\
           f'job_count: {self.job_count}\n' \
           f'average_calculation_time: {self.average_calculation_time}\n' \
           f'average_storage_time: {self.average_storage_time}\n' \
           f'average_total_runtime: {self.average_total_runtime}'

_NONE_YET = 'no jobs yet.'
_NEWLINE = '\n'
class JobStatBlock:
  def __init__(self, broken_down_job_stats:set[JobStats], aggregated_job_stats:JobStats):
    self._broken_down_job_stats = _NONE_YET if len(broken_down_job_stats) == 0 else dict()
    self.aggregated_job_stats   = _NONE_YET if aggregated_job_stats is None    else aggregated_job_stats
    
    for job_stat in broken_down_job_stats:
      if not isinstance(job_stat, JobStats):
        continue
      
      if job_stat.requested_distance not in self._broken_down_job_stats:
        self._broken_down_job_stats[job_stat.requested_distance] = dict()
      
      if job_stat.phrase_length not in self._broken_down_job_stats[job_stat.requested_distance]:
        self._broken_down_job_stats[job_stat.requested_distance][job_stat.phrase_length] = job_stat
        continue
      
      raise ValueError(f'for a block of job stats, each JobStats must have a unique (requested distance, phrase length) pair.  (found duplicate JobStats for (requested distance: {job_stat.requested_distance}, phrase length: {job_stat.phrase_length}).)')
  
  def __contains__(self, key):
    if isinstance(key, int):
      return key in self._broken_down_job_stats
    
    if isinstance(key, tuple) and len(key) == 2 and isinstance(key[0], int) and isinstance(key[1], int):
      return key[0] in self._broken_down_job_stats and key[1] in self._broken_down_job_stats[key[0]]
    
    raise TypeError('a key must be an integer or a tuple of two integers (a requested distance and a phrase length).')
  
  def __getitem__(self, key):
    if isinstance(key, int):
      return self._broken_down_job_stats[key]
    
    if isinstance(key, tuple) and len(key) == 2 and isinstance(key[0], int) and isinstance(key[1], int):
      if key[0] not in self._broken_down_job_stats:
        return None
      
      return self._broken_down_job_stats[key[0]].get(key[1], None)
    
    raise TypeError(f'key must be an int or a tuple of two integers (a request distance and a phrase length). (got {type(key)}).')
  
  def __iter__(self):
    return iter(self._broken_down_job_stats)
  
  def __repr__(self) -> str:
    return self._to_str(repr)
  
  def __str__(self) -> str:
    return self._to_str(str)
  
  def _to_str(self, str_fn:callable = str) -> str:
    result = 'JobStatBlock:' \
           '\n  requested_distances:'
    
    for dist in self._broken_down_job_stats:
      result += f'\n  - edit_distance: {dist}' \
                f'\n    phrase_lengths:'
      for length in self._broken_down_job_stats[dist]:
        result += f'\n    - phrase_length: {length}' \
                  f'\n      job_stats:\n        {str_fn(self._broken_down_job_stats[dist][length]).replace(_NEWLINE, _NEWLINE + "        ")}'
    
    result += '\n  aggregated_job_stats:\n' \
               f'    {str_fn(self.aggregated_job_stats).replace(_NEWLINE, _NEWLINE + "        ")}'
    
    return result
EMPTY_JOB_STAT_BLOCK = JobStatBlock(set(), None)