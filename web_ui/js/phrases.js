import { controls } from 'https://lorelid.net/js/controls.php';
import { phrases as phrase_api } from './api.js';

const content = document.getElementById('content');
const cancel_link_click = (event) =>
{
  event.preventDefault();
  return false;
};

const load_phrases_callback = (status_code, raw_body, parsed_body) =>
{
  if (status_code < 200 || 300 <= status_code || !('phrases' in parsed_body))
  {
    content.appendChild(document.createTextNode('status code: ' + status_code));
    content.appendChild(document.createElement('br'));
    content.appendChild(document.createTextNode('phrase error: ' + raw_body));
    return;
  }
  
  const phrases = parsed_body['phrases'];
  const phrase_table = document.createElement('table');
  
  for (let i in phrases)
  {
    
    
    const phrase = phrases[i];
    phrase.full_phrase = phrase.full_phrase.replaceAll('+', ' ');
    
    const phrase_anchor = document.createElement('a');
    phrase_anchor.href = 'phrase.php?id=' + phrase.id;
    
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
    // phrase_api.get(null, 1, 100, load_phrases_callback);
    const phrases =
    {
      phrases:
      [
        {
          id: 18513,
          words:
          [
            {
              id: 270824,
              word: 'longstrider'
            }
          ],
          full_phrase: 'longstrider',
          max_calculated_distance: 2
        },
        {
          id: 18526,
          words:
          [
            {
              id: 137438,
              word: 'misty'
            },
            {
              id: 219314,
              word: 'step'
            }
          ],
          full_phrase: 'misty+step',
          max_calculated_distance: 2
        },
        {
          id: 18517,
          words:
          [
            {
              id: 162372,
              word: 'pass'
            },
            {
              id: 267421,
              word: 'without'
            },
            {
              id: 237568,
              word: 'trace'
            }
          ],
          full_phrase: 'pass+without+trace',
          max_calculated_distance: 2
        }
      ],
      total_count: 29
    };
    load_phrases_callback(200, '', phrases);
  }
};