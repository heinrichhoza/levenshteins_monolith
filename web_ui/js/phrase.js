import { phrases as phrase_api } from './api.js';

import { controls } from 'https://lorelid.net/js/controls.php';
import { util } from 'https://lorelid.net/js/util.php';

const content = document.getElementById('content');
const page_size = 100;
const column_count = 4;
const row_count = page_size / column_count;

const escape_html = (text) =>
{
  // & is escaped first so that the entities added for < and > aren't escaped again.
  return ('' + text).replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;');
};

const get_display_text = (phrase) =>
{
  return escape_html(('' + phrase.full_phrase).replaceAll('+', ' '));
};

const get_phrase_id = () =>
{
  const phrase_id = parseInt(util.url.query_params.get('phrase_id'));
  
  if (!util.validators.is_a_number(phrase_id))
  {
    return null;
  }
  
  return phrase_id;
};

const has_phrases = (parsed_body) =>
{
  return parsed_body !== null && (typeof parsed_body) === 'object' && ('phrases' in parsed_body);
};

const create_page_link = (text, page_number, load_page_number) =>
{
  // these links reload one hideable area in place, so they don't navigate anywhere.
  const page_anchor = document.createElement('a');
  page_anchor.href = '#';
  page_anchor.appendChild(document.createTextNode(text));
  page_anchor.addEventListener('click', (event) =>
  {
    event.preventDefault();
    load_page_number(page_number);
    return false;
  });
  
  return page_anchor;
};

const create_page_navigation = (page_number, total_count, load_page_number) =>
{
  const page_count = Math.max(1, Math.ceil(total_count / page_size));
  const navigation = document.createElement('div');
  
  navigation.appendChild(document.createTextNode('[ '));
  
  if (page_number > 1)
  {
    navigation.appendChild(create_page_link('<<', page_number - 1, load_page_number));
  }
  else
  {
    navigation.appendChild(document.createTextNode('<<'));
  }
  
  navigation.appendChild(document.createTextNode(' page ' + page_number + ' of ' + page_count + ' '));
  
  if (page_number < page_count)
  {
    navigation.appendChild(create_page_link('>>', page_number + 1, load_page_number));
  }
  else
  {
    navigation.appendChild(document.createTextNode('>>'));
  }
  
  navigation.appendChild(document.createTextNode(' ]'));
  
  return navigation;
};

const create_phrase_table = (phrases) =>
{
  const phrase_table = document.createElement('table');
  
  // phrases fill each column top to bottom, so column c holds phrases c * row_count + 1 through (c + 1) * row_count.
  for (let row_index = 0; row_index < row_count; row_index++)
  {
    const table_row = document.createElement('tr');
    
    for (let column_index = 0; column_index < column_count; column_index++)
    {
      const table_cell = document.createElement('td');
      const similar_phrase = phrases[column_index * row_count + row_index];
      
      if (similar_phrase !== undefined)
      {
        const phrase_anchor = document.createElement('a');
        phrase_anchor.href = 'phrase.php?phrase_id=' + encodeURIComponent(similar_phrase.id);
        phrase_anchor.innerHTML = get_display_text(similar_phrase);
        
        table_cell.appendChild(phrase_anchor);
      }
      
      table_row.appendChild(table_cell);
    }
    
    phrase_table.appendChild(table_row);
  }
  
  return phrase_table;
};

const load_similar_phrases = (phrase_id, distance, area_content, page_number) =>
{
  const load_page_number = (new_page_number) =>
  {
    load_similar_phrases(phrase_id, distance, area_content, new_page_number);
  };
  
  const callback = (status_code, raw_body, parsed_body) =>
  {
    if (util.get_error_message(status_code, raw_body, parsed_body) !== null)
    {
      return;
    }
    
    if (!has_phrases(parsed_body))
    {
      util.message.set('similar phrase error (distance ' + distance + '): ' + raw_body, true);
      return;
    }
    
    const phrases = parsed_body['phrases'];
    const total_count = parsed_body['total_count'];
    
    area_content.replaceChildren();
    area_content.appendChild(create_page_navigation(page_number, total_count, load_page_number));
    area_content.appendChild(create_phrase_table(phrases));
    area_content.appendChild(create_page_navigation(page_number, total_count, load_page_number));
  };
  
  phrase_api.get_similar_phrases(phrase_id, distance, null, page_number, page_size, callback);
};

const create_distance_area = (phrase_id, distance) =>
{
  const area_id = 'distance_' + distance;
  const area = controls.get_hideable_area(area_id, 'distance ' + distance, false);
  
  // get_hideable_area leaves its content visible even when it starts hidden, so hide it here.
  area.content.style.display = 'none';
  
  // each area loads its phrases the first time it's shown rather than all at once when the page loads.
  let is_loaded = false;
  const show_link = area.parent.querySelector('#' + area_id + '_show_link');
  show_link.addEventListener('click', (event) =>
  {
    if (is_loaded)
    {
      return;
    }
    
    is_loaded = true;
    load_similar_phrases(phrase_id, distance, area.content, 1);
  });
  
  return area.parent;
};

const load_phrase_callback = (phrase_id) =>
{
  return (status_code, raw_body, parsed_body) =>
  {
    if (util.get_error_message(status_code, raw_body, parsed_body) !== null)
    {
      return;
    }
    
    if (!has_phrases(parsed_body))
    {
      util.message.set('phrase error: ' + raw_body, true);
      return;
    }
    
    if (parsed_body['phrases'].length === 0)
    {
      util.message.set('no phrase has the id ' + phrase_id + '.', true);
      return;
    }
    
    const phrase = parsed_body['phrases'][0];
    
    const phrase_heading = document.createElement('h2');
    phrase_heading.innerHTML = get_display_text(phrase);
    content.appendChild(phrase_heading);
    
    for (let distance = 0; distance <= phrase.max_calculated_distance; distance++)
    {
      content.appendChild(create_distance_area(phrase_id, distance));
    }
  };
};

export const phrase =
{
  load_page: (event) =>
  {
    const phrase_id = get_phrase_id();
    
    if (phrase_id === null)
    {
      util.message.set('the "phrase_id" query parameter must be a number.', true);
      return;
    }
    
    phrase_api.get(phrase_id, null, 1, 1, load_phrase_callback(phrase_id));
  }
};