import { words as word_api } from './api.js';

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

const get_page_number = () =>
{
  const page_number = parseInt(util.url.query_params.get('page_number'));
  
  if (!util.validators.is_a_number(page_number) || page_number < 1)
  {
    return 1;
  }
  
  return page_number;
};

const get_word_part = () =>
{
  const word_part = util.url.query_params.get('word_part');
  
  if (word_part === null || word_part.trim().length === 0)
  {
    return null;
  }
  
  return word_part.trim();
};

const create_filter_form = (word_part) =>
{
  // the form submits word_part as a query parameter without page_number, so a new filter always starts on page 1.
  const filter_form = document.createElement('form');
  filter_form.method = 'get';
  filter_form.action = 'words.php';
  
  const word_part_input = document.createElement('input');
  word_part_input.type = 'text';
  word_part_input.name = 'word_part';
  word_part_input.id = 'word_part';
  word_part_input.value = (word_part === null ? '' : word_part);
  
  const word_part_label = document.createElement('label');
  word_part_label.htmlFor = word_part_input.id;
  word_part_label.appendChild(document.createTextNode('word part: '));
  
  const filter_button = document.createElement('input');
  filter_button.type = 'submit';
  filter_button.value = 'filter';
  
  filter_form.appendChild(word_part_label);
  filter_form.appendChild(word_part_input);
  filter_form.appendChild(document.createTextNode(' '));
  filter_form.appendChild(filter_button);
  
  if (word_part !== null)
  {
    const clear_anchor = document.createElement('a');
    clear_anchor.href = 'words.php';
    clear_anchor.appendChild(document.createTextNode('clear'));
    
    filter_form.appendChild(document.createTextNode(' '));
    filter_form.appendChild(clear_anchor);
  }
  
  return filter_form;
};

const create_page_link = (text, page_number, word_part) =>
{
  const page_anchor = document.createElement('a');
  page_anchor.href = 'words.php?page_number=' + page_number;
  
  if (word_part !== null)
  {
    page_anchor.href += '&word_part=' + encodeURIComponent(word_part);
  }
  
  page_anchor.appendChild(document.createTextNode(text));
  
  return page_anchor;
};

const create_page_navigation = (page_number, total_count, word_part) =>
{
  const page_count = Math.max(1, Math.ceil(total_count / page_size));
  const navigation = document.createElement('div');
  
  navigation.appendChild(document.createTextNode('[ '));
  
  if (page_number > 1)
  {
    navigation.appendChild(create_page_link('<<', page_number - 1, word_part));
  }
  else
  {
    navigation.appendChild(document.createTextNode('<<'));
  }
  
  navigation.appendChild(document.createTextNode(' page ' + page_number + ' of ' + page_count + ' '));
  
  if (page_number < page_count)
  {
    navigation.appendChild(create_page_link('>>', page_number + 1, word_part));
  }
  else
  {
    navigation.appendChild(document.createTextNode('>>'));
  }
  
  navigation.appendChild(document.createTextNode(' ]'));
  
  return navigation;
};

const create_word_table = (words) =>
{
  const word_table = document.createElement('table');
  
  // words fill each column top to bottom, so column c holds words c * row_count + 1 through (c + 1) * row_count.
  for (let row_index = 0; row_index < row_count; row_index++)
  {
    const table_row = document.createElement('tr');
    
    for (let column_index = 0; column_index < column_count; column_index++)
    {
      const table_cell = document.createElement('td');
      const word = words[column_index * row_count + row_index];
      
      if (word !== undefined)
      {
        const word_anchor = document.createElement('a');
        word_anchor.href = 'phrases.php?filter_word_id=' + encodeURIComponent(word.id);
        word_anchor.innerHTML = escape_html(word.word);
        
        table_cell.appendChild(word_anchor);
      }
      
      table_row.appendChild(table_cell);
    }
    
    word_table.appendChild(table_row);
  }
  
  return word_table;
};

const load_words_callback = (page_number, word_part) =>
{
  return (status_code, raw_body, parsed_body) =>
  {
    if (util.get_error_message(status_code, raw_body, parsed_body) !== null)
    {
      return;
    }
    
    if (parsed_body === null || typeof parsed_body !== 'object' || !('words' in parsed_body))
    {
      util.message.set('word error: ' + raw_body, true);
      return;
    }
    
    const words = parsed_body['words'];
    const total_count = parsed_body['total_count'];
    
    content.appendChild(create_page_navigation(page_number, total_count, word_part));
    content.appendChild(create_word_table(words));
    content.appendChild(create_page_navigation(page_number, total_count, word_part));
  };
};

export const words =
{
  load_page: (event) =>
  {
    const page_number = get_page_number();
    const word_part = get_word_part();
    
    content.appendChild(create_filter_form(word_part));
    
    word_api.get(null, word_part, page_number, page_size, load_words_callback(page_number, word_part));
  }
};