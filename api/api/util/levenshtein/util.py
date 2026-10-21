from models.http import FormParams
from util.infrastructure.response_list_modifiers import parse_page_size

class PaginationQueryParams(FormParams):
  PAGE_NUMBER = 'page_number', False, int,             'page number', 'page number', 1,   'the 1-based number of the page to get.'
  PAGE_SIZE   = 'page_size',   False, parse_page_size, 'page size',   'page size',   100, 'the number of words per page to get.'