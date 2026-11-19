import { controls } from 'https://lorelid.net/js/controls.php';
import { phrases as phrase_api } from './api.js';

const content = document.getElementById('content');

const load_phrases_callback = (status_code, raw_body, parsed_body) =>
{
  if (status_code < 200 || 300 <= status_code || !('phrases' in parsed_body))
  {
    content.appendChild(document.createTextNode('status code: ' + status_code));
    content.appendChild(document.createElement('br'));
    content.appendChild(document.createTextNode('phrase error: ' + raw_body));
    return;
  }
  
  let phrases = parsed_body['phrases'];
  
  for (i in phrases)
  {
    let phrase = phrases[i];
    content.appendChild(document.createTextNode(phrase.full_phrase));
    content.appendChild(document.createElement('br'));
  }
}

export const phrases =
{
  load_page: (event) =>
  {
    phrase_api.get(1, 100, load_phrases_callback);
  }
};