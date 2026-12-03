import { phrases as phrase_api, words as word_api } from './api.js';

import { controls } from 'https://lorelid.net/js/controls.php';
import { util } from 'https://lorelid.net/js/util.php';

const content = document.getElementById('content');
const page_size = 100;
const column_count = 4;
const row_count = page_size / column_count;

// the filter word applies to every distance area. its text is only used for display, so the id is enough to filter by while the text is being fetched.
const filter_word =
{
  id: null,
  text: null
};
const distance_areas = [];
let filter_status = null;

const escape_html = (text) =>
{
  // & is escaped first so that the entities added for < and > aren't escaped again.
  return ('' + text).replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;');
};

const get_display_text = (phrase) =>
{
  return escape_html(('' + phrase.full_phrase).replaceAll('+', ' '));
};

const get_numeric_query_param = (param_name) =>
{
  const value = parseInt(util.url.query_params.get(param_name));
  
  if (!util.validators.is_a_number(value))
  {
    return null;
  }
  
  return value;
};

const has_list = (parsed_body, list_name) =>
{
  return parsed_body !== null && (typeof parsed_body) === 'object' && (list_name in parsed_body);
};

const create_action_link = (text, action) =>
{
  // action links run a function in place instead of navigating anywhere.
  const action_anchor = document.createElement('a');
  action_anchor.href = '#';
  action_anchor.innerHTML = escape_html(text);
  action_anchor.addEventListener('click', (event) =>
  {
    event.preventDefault();
    action();
    return false;
  });
  
  return action_anchor;
};

const create_page_navigation = (page_number, total_count, load_page_number) =>
{
  const page_count = Math.max(1, Math.ceil(total_count / page_size));
  const navigation = document.createElement('div');
  
  navigation.appendChild(document.createTextNode('[ '));
  
  if (page_number > 1)
  {
    navigation.appendChild(create_action_link('<<', () => load_page_number(page_number - 1)));
  }
  else
  {
    navigation.appendChild(document.createTextNode('<<'));
  }
  
  navigation.appendChild(document.createTextNode(' page ' + page_number + ' of ' + page_count + ' '));
  
  if (page_number < page_count)
  {
    navigation.appendChild(create_action_link('>>', () => load_page_number(page_number + 1)));
  }
  else
  {
    navigation.appendChild(document.createTextNode('>>'));
  }
  
  navigation.appendChild(document.createTextNode(' ]'));
  
  return navigation;
};

const create_column_table = (items, create_cell_content) =>
{
  const column_table = document.createElement('table');
  
  // items fill each column top to bottom, so column c holds items c * row_count + 1 through (c + 1) * row_count.
  for (let row_index = 0; row_index < row_count; row_index++)
  {
    const table_row = document.createElement('tr');
    
    for (let column_index = 0; column_index < column_count; column_index++)
    {
      const table_cell = document.createElement('td');
      const item = items[column_index * row_count + row_index];
      
      if (item !== undefined)
      {
        table_cell.appendChild(create_cell_content(item));
      }
      
      table_row.appendChild(table_cell);
    }
    
    column_table.appendChild(table_row);
  }
  
  return column_table;
};

const show_paged_list = (container, items, page_number, total_count, load_page_number, create_cell_content) =>
{
  container.replaceChildren();
  container.appendChild(create_page_navigation(page_number, total_count, load_page_number));
  container.appendChild(create_column_table(items, create_cell_content));
  container.appendChild(create_page_navigation(page_number, total_count, load_page_number));
};

const create_phrase_link = (similar_phrase) =>
{
  const phrase_anchor = document.createElement('a');
  phrase_anchor.href = 'phrase.php?phrase_id=' + encodeURIComponent(similar_phrase.id);
  phrase_anchor.innerHTML = get_display_text(similar_phrase);
  
  return phrase_anchor;
};

const load_similar_phrases = (phrase_id, distance_area, page_number) =>
{
  const load_page_number = (new_page_number) =>
  {
    load_similar_phrases(phrase_id, distance_area, new_page_number);
  };
  
  const callback = (status_code, raw_body, parsed_body) =>
  {
    if (util.get_error_message(status_code, raw_body, parsed_body) !== null)
    {
      return;
    }
    
    if (!has_list(parsed_body, 'phrases'))
    {
      util.message.set('similar phrase error (distance ' + distance_area.distance + '): ' + raw_body, true);
      return;
    }
    
    show_paged_list(distance_area.content, parsed_body['phrases'], page_number, parsed_body['total_count'], load_page_number, create_phrase_link);
  };
  
  distance_area.is_loaded = true;
  phrase_api.get_similar_phrases(phrase_id, distance_area.distance, filter_word.id, page_number, page_size, callback);
};

const show_filter_status = () =>
{
  filter_status.replaceChildren();
  filter_status.appendChild(document.createTextNode('filter word: '));
  
  if (filter_word.id === null)
  {
    filter_status.appendChild(document.createTextNode('none'));
    return;
  }
  
  const word_text = document.createElement('span');
  word_text.innerHTML = escape_html(filter_word.text === null ? '(id ' + filter_word.id + ')' : filter_word.text);
  
  filter_status.appendChild(word_text);
  filter_status.appendChild(document.createTextNode(' [ '));
  filter_status.appendChild(create_action_link('clear', () => set_filter_word(null, null)));
  filter_status.appendChild(document.createTextNode(' ]'));
};

const set_filter_word = (word_id, word_text) =>
{
  filter_word.id = word_id;
  filter_word.text = word_text;
  
  // the query parameter is updated without reloading the page so that the filter survives a refresh.
  if (word_id === null)
  {
    util.url.query_params.remove('filter_word_id');
  }
  else
  {
    util.url.query_params.set('filter_word_id', word_id);
  }
  
  show_filter_status();
  
  // areas that have already been loaded go back to page 1 with the new filter. the rest pick it up when they're first shown.
  for (const distance_area of distance_areas)
  {
    if (distance_area.is_loaded)
    {
      load_similar_phrases(distance_area.phrase_id, distance_area, 1);
    }
  }
};

const load_filter_word_text = () =>
{
  const callback = (status_code, raw_body, parsed_body) =>
  {
    if (util.get_error_message(status_code, raw_body, parsed_body) !== null)
    {
      return;
    }
    
    if (!has_list(parsed_body, 'words') || parsed_body['words'].length === 0)
    {
      util.message.set('no word has the id ' + filter_word.id + ', so the filter word was cleared.', true);
      set_filter_word(null, null);
      return;
    }
    
    filter_word.text = parsed_body['words'][0].word;
    show_filter_status();
  };
  
  word_api.get(filter_word.id, null, 1, 1, callback);
};

const create_word_link = (word) =>
{
  return create_action_link(word.word, () => set_filter_word(word.id, word.word));
};

const load_words = (word_container, word_part, page_number) =>
{
  const load_page_number = (new_page_number) =>
  {
    load_words(word_container, word_part, new_page_number);
  };
  
  const callback = (status_code, raw_body, parsed_body) =>
  {
    if (util.get_error_message(status_code, raw_body, parsed_body) !== null)
    {
      return;
    }
    
    if (!has_list(parsed_body, 'words'))
    {
      util.message.set('word error: ' + raw_body, true);
      return;
    }
    
    show_paged_list(word_container, parsed_body['words'], page_number, parsed_body['total_count'], load_page_number, create_word_link);
  };
  
  word_api.get(null, word_part, page_number, page_size, callback);
};

const create_word_part_form = (word_container) =>
{
  // submitting this form reloads the word list in place instead of navigating.
  const word_part_form = document.createElement('form');
  
  const word_part_input = document.createElement('input');
  word_part_input.type = 'text';
  word_part_input.id = 'word_part';
  
  const word_part_label = document.createElement('label');
  word_part_label.htmlFor = word_part_input.id;
  word_part_label.appendChild(document.createTextNode('word part: '));
  
  const filter_button = document.createElement('input');
  filter_button.type = 'submit';
  filter_button.value = 'filter';
  
  word_part_form.appendChild(word_part_label);
  word_part_form.appendChild(word_part_input);
  word_part_form.appendChild(document.createTextNode(' '));
  word_part_form.appendChild(filter_button);
  
  word_part_form.addEventListener('submit', (event) =>
  {
    event.preventDefault();
    
    const word_part = word_part_input.value.trim();
    load_words(word_container, (word_part.length === 0 ? null : word_part), 1);
    
    return false;
  });
  
  return word_part_form;
};

const on_first_show = (area_id, area_parent, action) =>
{
  let has_been_shown = false;
  const show_link = area_parent.querySelector('#' + area_id + '_show_link');
  
  show_link.addEventListener('click', (event) =>
  {
    if (has_been_shown)
    {
      return;
    }
    
    has_been_shown = true;
    action();
  });
};

const create_filter_area = () =>
{
  const area_id = 'filter';
  const area = controls.get_hideable_area(area_id, 'filter', false);
  
  filter_status = document.createElement('div');
  show_filter_status();
  
  const word_container = document.createElement('div');
  
  area.content.appendChild(filter_status);
  area.content.appendChild(create_word_part_form(word_container));
  area.content.appendChild(word_container);
  
  // the word list loads the first time the filter is shown rather than when the page loads.
  on_first_show(area_id, area.parent, () => load_words(word_container, null, 1));
  
  return area.parent;
};

const create_distance_area = (phrase_id, distance) =>
{
  const area_id = 'distance_' + distance;
  const area = controls.get_hideable_area(area_id, 'distance ' + distance, false);
  
  const distance_area =
  {
    phrase_id: phrase_id,
    distance: distance,
    content: area.content,
    is_loaded: false
  };
  distance_areas.push(distance_area);
  
  // each area loads its phrases the first time it's shown rather than all at once when the page loads.
  on_first_show(area_id, area.parent, () =>
  {
    if (!distance_area.is_loaded)
    {
      load_similar_phrases(phrase_id, distance_area, 1);
    }
  });
  
  return area.parent;
};

const show_invalid_phrase_id = () =>
{
  const phrases_anchor = document.createElement('a');
  phrases_anchor.href = 'phrases.php';
  phrases_anchor.appendChild(document.createTextNode('pick a valid phrase from the list of phrases.'));
  
  content.appendChild(document.createTextNode('the phrase id is missing or isn\'t a number. '));
  content.appendChild(phrases_anchor);
};

const load_phrase_callback = (phrase_id) =>
{
  return (status_code, raw_body, parsed_body) =>
  {
    if (util.get_error_message(status_code, raw_body, parsed_body) !== null)
    {
      return;
    }
    
    if (parsed_body === null || (typeof parsed_body) !== 'object')
    {
      util.message.set('phrase error: ' + raw_body, true);
      return;
    }
    
    // the api may return the phrase on its own (GET /phrases/{id}) or inside a list (GET /phrases).
    const returned_phrases = (has_list(parsed_body, 'phrases') ? parsed_body['phrases'] : [ parsed_body ]);
    
    // only accept the phrase that was asked for, in case the api returns some other phrase.
    const phrase = returned_phrases.find((listed_phrase) => listed_phrase.id === phrase_id);
    
    if (phrase === undefined)
    {
      util.message.set('no phrase has the id ' + phrase_id + '.', true);
      return;
    }
    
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
    const phrase_id = get_numeric_query_param('phrase_id');
    
    if (phrase_id === null)
    {
      show_invalid_phrase_id();
      return;
    }
    
    // the filter goes in first so that it stays at the top of the page above the phrase.
    content.appendChild(create_filter_area());
    
    filter_word.id = get_numeric_query_param('filter_word_id');
    
    if (filter_word.id !== null)
    {
      show_filter_status();
      load_filter_word_text();
    }
    
    phrase_api.get(phrase_id, null, null, null, load_phrase_callback(phrase_id));
  }
};