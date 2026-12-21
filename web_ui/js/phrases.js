import { phrases as phrase_api } from './api.js';

import { controls } from 'https://lorelid.net/js/controls.php';
import { util } from 'https://lorelid.net/js/util.php';

const content = document.getElementById('content');
const cancel_link_click = (event) =>
{
  event.preventDefault();
  return false;
};

const load_phrases_callback = (status_code, raw_body, parsed_body) =>
{
  if (util.get_error_message(status_code, raw_body, parsed_body) !== null)
  {
    return;
  }
  
  if (parsed_body === null || (typeof parsed_body) !== 'object' || !('phrases' in parsed_body))
  {
    util.message.set('phrase error (' + status_code + '): ' + raw_body + '\n\nparsed:\n' + parsed_body, true);
    return;
  }
  
  const phrases = parsed_body['phrases'];
  const phrase_table = document.createElement('table');
  
  for (let i in phrases)
  {
    const phrase = phrases[i];
    phrase.full_phrase = phrase.full_phrase.replaceAll('+', ' ');
    
    const phrase_anchor = document.createElement('a');
    phrase_anchor.href = 'phrase.php?phrase_id=' + phrase.id;
    
    const phrase_text_node = document.createTextNode(phrase.full_phrase);
    phrase_anchor.appendChild(phrase_text_node);
    
    content.appendChild(phrase_anchor);
    content.appendChild(document.createElement('br'));
  }
};

export const phrases =
{
  load_page: (event) =>
  {
    const filter_word_id = util.url.query_params.get('filter_word_id');
    
    phrase_api.get(null, filter_word_id, 1, 'all', load_phrases_callback);
  }
};