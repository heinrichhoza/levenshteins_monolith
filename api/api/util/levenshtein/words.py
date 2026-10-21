from models.http import FormParams
from util.infrastructure.response_list_modifiers import parse_page_size

class GetWordsQueryParams(FormParams):
  WORD_PART   = 'word_part',   False, str,             'word part',   'word part',   None, 'the center part of a word to get; if omitted, all words will be returned.'