from models.http import FormParams

class GetWordsQueryParams(FormParams):
  WORD_PART   = 'word_part',   False, str,             'word part',   'word part',   None, 'the center part of a word to get; if omitted, all words will be returned.'