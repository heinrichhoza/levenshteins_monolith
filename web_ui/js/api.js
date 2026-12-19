import { ajax_loader } from 'https://lorelid.net/js/ajax.php';
import { util } from 'https://lorelid.net/js/util.php';

const ajax = ajax_loader.load_module('https', 'repercussivegaming.center', 10444);

export const jobs = (() =>
{
  const base_path = '/jobs';
  
  const result =
  {
    statuses:
    {
      0: 'requested',
      1: 'in progress',
      2: 'completed',
      3: 'abandoned'
    },
    get: (() =>
    {
      const headers = { };
      const body    = '';
      
      return function(status_id, page_number, page_size, callback)
      {
        if (util.validators.is_a_number(status_id))
        {
          status_id = util.value_parsers.parse_int(status_id);
        }
        else
        {
          status_id = null;
        }
        
        if (util.validators.is_a_number(page_number))
        {
          page_number = util.value_parsers.parse_int(page_number);
        }
        else
        {
          page_number = 1;
        }
        
        if (util.validators.is_a_number(page_size))
        {
          page_size = util.value_parsers.parse_int(page_size);
        }
        else
        {
          page_size = 'all';
        }
        
        const query_params = (() =>
        {
          const result =
          {
            page_number: page_number,
            page_size: page_size
          };
          
          if (status_id !== null)
          {
            result.status_id = status_id;
          }
          
          return result;
        })();
        
        ajax.send_request(ajax.allowed_request_methods.GET, base_path, headers, query_params, body, callback, true);
      };
    })(),
    submit: function(phrase_text, callback)
    {
      phrase_text = ('' + phrase_text).toLowerCase();
      for (let i = 0; i < phrase_text.length; ++i)
      {
        const c = phrase_text.charAt(i);
        
        if (('a' <= c && c <= 'z') || c == ' ')
        {
          continue;
        }
        
        util.message.set('a phrase can only contain letters and spaces.  (found "' + c + '".)');
        return;
      }
      
      const headers = {'Content-Type': 'application/json'};
      const query_params = {};
      const body = '{"phrase": "' + phrase_text + '", "requested_distance": 2}';
      
      ajax.send_request(ajax.allowed_request_methods.POST, base_path, headers, query_params, body, callback, true);
    },
    stats: (() =>
    {
      const request_method = ajax.allowed_request_methods.GET;
      const rel_path = base_path + '/stats';
      const headers = {};
      const query_params = {};
      const body = '';
      
      return function(callback)
      {
        ajax.send_request(request_method, rel_path, headers, query_params, body, callback, true);
      };
    })()
  };
  
  return result;
})();

export const phrases = (() =>
{
  const base_path     = '/phrases';
  const empty_headers = {};
  const empty_body    = '';
  
  const result =
  {
    get: function(phrase_id, filter_word_id, page_number, page_size, callback)
    {
      if (util.validators.is_a_number(phrase_id))
      {
        phrase_id = util.value_parsers.parse_int(phrase_id);
      }
      else
      {
        phrase_id = null;
      }
      
      if (util.validators.is_a_number(filter_word_id))
      {
        filter_word_id = util.value_parsers.parse_int(filter_word_id);
      }
      else
      {
        filter_word_id = null;
      }
      
      if (util.validators.is_a_number(page_number))
      {
        page_number = util.value_parsers.parse_int(page_number);
      }
      else
      {
        page_number = 1;
      }
      
      if (util.validators.is_a_number(page_size))
      {
        page_size = util.value_parsers.parse_int(page_size);
      }
      else
      {
        page_size = 'all';
      }
      
      const rel_path = (() =>
      {
        let result = base_path;
        
        if (phrase_id !== null)
        {
          result += '/' + phrase_id;
        }
        
        return result;
      })();
      const query_params = (() =>
      {
        const result = 
        {
          page_number: page_number,
          page_size: page_size
        };
        
        if (filter_word_id !== null)
        {
          result.filter_word = filter_word_id;
        }
        
        return result;
      })();
      
      ajax.send_request(ajax.allowed_request_methods.GET, rel_path, empty_headers, query_params, empty_body, callback, true);
    },
    
    get_similar_phrases: function(source_phrase_id, distance, filter_word_id, page_number, page_size, callback)
    {
      if (util.validators.is_a_number(source_phrase_id))
      {
        source_phrase_id = util.value_parsers.parse_int(source_phrase_id);
      }
      else
      {
        throw new Error('a phrase id must be a number.');
      }
      
      if (util.validators.is_a_number(distance))
      {
        distance = util.value_parsers.parse_int(distance);
      }
      else
      {
        throw new Error('an edit distance must be a number.');
      }
      
      if (util.validators.is_a_number(page_number))
      {
        page_number = util.value_parsers.parse_int(page_number);
      }
      else
      {
        page_number = 1;
      }
      
      if (util.validators.is_a_number(page_size))
      {
        page_size = util.value_parsers.parse_int(page_size);
      }
      else
      {
        page_size = 'all';
      }
      
      const rel_path = base_path + '/' + source_phrase_id + '/to_distance/' + distance;
      const query_params = (() =>
      {
        const result =
        {
          page_number: page_number,
          page_size: page_size
        };
        
        if (filter_word_id !== null)
        {
          result.filter_word = filter_word_id;
        }
        
        return result;
      })();
      
      ajax.send_request(ajax.allowed_request_methods.GET, rel_path, empty_headers, query_params, empty_body, callback, true);
    }
  };
  
  return result;
})();

export const words = (() =>
{
  const base_path = '/words';
  const word_lookup = {};
  
  const result =
  {
    get: function(word_id, word_part, page_number, page_size, callback)
    {
      if (util.validators.is_a_number(word_id))
      {
        word_id = util.value_parsers.parse_int(word_id);
      }
      else
      {
        word_id = null;
      }
      
      if (word_part === undefined)
      {
        word_part = null;
      }
      
      if (word_part !== null)
      {
        word_part = '' + word_part;
      }
      
      if (util.validators.is_a_number(page_number))
      {
        page_number = util.value_parsers.parse_int(page_number);
      }
      else
      {
        page_number = 1;
      }
      
      if (util.validators.is_a_number(page_size))
      {
        page_size = util.value_parsers.parse_int(page_size);
      }
      else
      {
        page_size = 100;
      }
      
      const headers = {};
      const query_params = (() =>
      {
        let result = 
        {
          page_number: page_number,
          page_size: page_size
        };
        
        if (word_id !== null)
        {
          result.word_id = word_id;
        }
        
        if (word_part !== null)
        {
          result.word_part = word_part;
        }
        
        return result;
      })();
      const body = '';
      
      ajax.send_request(ajax.allowed_request_methods.GET, base_path, headers, query_params, body, callback, true);
    }
  };
  
  // cache in memory
  // this would happen each time a page is loaded or refreshed and would probly take too long, given that there are ~270k words in the database.
  // const cache_words = (status_code, raw_body, parsed_body) =>
  // {
  //   if (status_code < 200 || 300 <= status_code || !('words' in parsed_body))
  //   {
  //     content.appendChild(document.createTextNode('status code: ' + status_code));
  //     content.appendChild(document.createElement('br'));
  //     content.appendChild(document.createTextNode('get all words error: ' + raw_body));
  //     return;
  //   }
  //   
  //   const words = parsed_body['words'];
  //   for (let i in words)
  //   {
  //     const word = words[i];
  //     
  //     word_lookup[word.id]   = word;
  //     word_lookup[word.word] = word;
  //   }
  // };
  // result.get(null, 1, null, cache_words);
  
  return result;
})();