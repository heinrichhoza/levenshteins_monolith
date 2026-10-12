class Word:
  def __init__(self, word_id:int, word:str):
    self.id = word_id
    self.word = word

class Phrase:
  def __init__(self, phrase_id:int, words:list[Word], similar_phrases:dict[int, 'Phrase']):
    self.id = phrase_id
    self.words = words
    self.similar_phrases = similar_phrases