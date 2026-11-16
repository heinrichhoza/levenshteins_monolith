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
  
  def __repr__(self) -> str:
    return f'Job({str(self)})'
  
  def __str__(self) -> str:
    return f'{self.id}. {self.phrase.full_phrase} ({self.phrase.id}) to edit distance {self.requested_distance}'