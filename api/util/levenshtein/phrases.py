from models.http import FormParams

class GetPhraseQueryParams(FormParams):
  MAX_SIMILAR_PHRASES_PER_DISTANCE = 'max_similar_phrases_per_distance', False, int, 'integer', 'an integer', None, 'the maximum number of similar phrases to get for each distance; 0 gets none, and if omitted, all similar phrases will be returned.'