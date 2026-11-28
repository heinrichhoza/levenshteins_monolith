import { util } from 'https://lorelid.net/js/util.php';
import { words as word_api } from './api.js';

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
  
  if (isNaN(page_number) || page_number < 1)
  {
    return 1;
  }
  
  return page_number;
};

const create_page_link = (text, page_number) =>
{
  const page_anchor = document.createElement('a');
  page_anchor.href = 'words.php?page_number=' + page_number;
  page_anchor.appendChild(document.createTextNode(text));
  
  return page_anchor;
};

const create_page_navigation = (page_number, total_count) =>
{
  const page_count = Math.max(1, Math.ceil(total_count / page_size));
  const navigation = document.createElement('div');
  
  navigation.appendChild(document.createTextNode('[ '));
  
  if (page_number > 1)
  {
    navigation.appendChild(create_page_link('&lt;&lt;', page_number - 1));
  }
  else
  {
    navigation.appendChild(document.createTextNode('&lt;&lt;'));
  }
  
  navigation.appendChild(document.createTextNode(' page ' + page_number + ' of ' + page_count + ' '));
  
  if (page_number < page_count)
  {
    navigation.appendChild(create_page_link('&gt;&gt;', page_number + 1));
  }
  else
  {
    navigation.appendChild(document.createTextNode('&gt;&gt;'));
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

const load_words_callback = (page_number) =>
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
    
    content.appendChild(create_page_navigation(page_number, total_count));
    content.appendChild(create_word_table(words));
    content.appendChild(create_page_navigation(page_number, total_count));
  };
};

export const words =
{
  load_page: (event) =>
  {
    const page_number = get_page_number();
    
    word_api.get(null, null, page_number, page_size, load_words_callback(page_number));
  }
};