class Word:
  def __init__(self, word_id:int, word:str):
    self.id = word_id
    self.word = word

class Phrase:
  def __init__(self, phrase_id:int, words:list[Word]):
    self.id = phrase_id
    self.words = words