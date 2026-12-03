from logic.phrases import get_phrases
from logic.words import get_words
from util.infrastructure.response_list_modifiers import PageInfo

_all_words = set(get_words(word_part=None, include_unmatchable_words=False, page_info=PageInfo(1, None))[0])

WORDS_BY_TOKEN = { word.word: word for word in _all_words }
WORD_TOKENS = set(word.word for word in get_words(word_part=None, include_unmatchable_words=False, page_info=PageInfo(1, None))[0]) # CURATED_WORDS | INFLECTED_WORDS

PHRASES_BY_FULL_PHRASE = { phrase.full_phrase: phrase for phrase in get_phrases(calculated_only=False, page_info=PageInfo(1, None))[0] }