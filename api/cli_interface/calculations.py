from logic.words import get_words
from util.infrastructure.response_list_modifiers import PageInfo

# from english_words import get_english_words_set
# from wordfreq import iter_wordlist
# from nltk.corpus import words as nltk_words
#
# def is_alpha_word(word):
#   return word.isalpha() and word.isascii() and (len(word) > 1 or word in ('a', 'i'))
#
# def is_regular_inflection(word, known_words):
#   for suffix in ('s', 'es', 'ed', 'ing', 'er', 'est', 'ly'):
#     if word.endswith(suffix) and len(word) > len(suffix) + 1:
#       stem = word[:-len(suffix)]
#       if stem in known_words:
#         return True
#       if len(stem) >= 2 and stem[-1] == stem[-2] and stem[:-1] in known_words:
#         return True
#       if stem + 'e' in known_words:
#         return True
#   return False
#
# CURATED_WORDS = {word for word in (w.lower() for w in nltk_words.words()) if is_alpha_word(word)}
# CANDIDATE_WORDS = get_english_words_set(['web2', 'gcide'], lower=True) | set(iter_wordlist('en'))
# CANDIDATE_WORDS = {word for word in CANDIDATE_WORDS if is_alpha_word(word)}
# INFLECTED_WORDS = {word for word in CANDIDATE_WORDS if word not in CURATED_WORDS and is_regular_inflection(word, CURATED_WORDS)}

ENGLISH_WORDS = set(get_words(word_part=None, include_unmatchable_words=False, page_info=PageInfo(1, None))) # CURATED_WORDS | INFLECTED_WORDS

class TrieNode:
  def __init__(self):
    self.children = {}
    self.is_word = False

def build_trie(words):
  root = TrieNode()
  
  for word in words:
    node = root
    for char in word:
      node = node.children.setdefault(char, TrieNode())
    node.is_word = True
  
  return root

TRIE_ROOT = build_trie(ENGLISH_WORDS)

def levenshtein_distance(a:str, b:str) -> int:
  previous_row = list(range(len(b) + 1))
  
  for i, char_a in enumerate(a, start=1):
    current_row = [i]
    
    for j, char_b in enumerate(b, start=1):
      cost = 0 if char_a == char_b else 1
      current_row.append(
        min(
          previous_row[j] + 1,
          current_row[j - 1] + 1,
          previous_row[j - 1] + cost,
        )
      )
    
    previous_row = current_row
  
  return previous_row[-1]

def _search_phrases(target:str, max_distance:int, ignore_spaces:bool = True) -> dict[int, set[str]]:
  target_length = len(target)
  empty_row = list(range(target_length + 1))
  result = {}
  
  def step(row, char):
    new_row = [row[0] + 1]
    
    for j in range(1, target_length + 1):
      cost = 0 if char == target[j - 1] else 1
      new_row.append(
        min(
          row[j] + 1,
          new_row[j - 1] + 1,
          row[j - 1] + cost,
        )
      )
    
    return new_row
  
  def recurse(node, row, word_chars, words_so_far):
    if node.is_word:
      distance = row[target_length]
      
      if distance <= max_distance:
        phrase = ' '.join(words_so_far + [''.join(word_chars)])
        result.setdefault(distance, set()).add(phrase)
      
      boundary_row = row if ignore_spaces else step(row, ' ')
      
      if min(boundary_row) <= max_distance:
        recurse(TRIE_ROOT, boundary_row, [], words_so_far + [''.join(word_chars)])
    
    for char, child in node.children.items():
      new_row = step(row, char)
      
      if min(new_row) <= max_distance:
        recurse(child, new_row, word_chars + [char], words_so_far)
  
  recurse(TRIE_ROOT, empty_row, [], [])
  
  return result

def get_phrases_from_phrase(phrase:str, max_distance:int = 8, ignore_spaces:bool = True) -> dict[int, set[str]]:
  words = phrase.lower().split()
  target = ''.join(words) if ignore_spaces else ' '.join(words)
  
  return _search_phrases(target, max_distance, ignore_spaces)