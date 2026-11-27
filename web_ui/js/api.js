import { ajax_loader } from 'https://lorelid.net/js/ajax.php';

const ajax = ajax_loader.load_module('https', 'repercussivegaming.center', 10081);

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
    get: function(status_id, callback)
    {
      page_number = 1;
      page_size = 'all';
      
      if (isNaN(status_id))
      {
        status_id = null;
      }
      else
      {
        status_id = parseInt(status_id);
      }
      
      const headers = {};
      const query_params = (() =>
      {
        let result = 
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
      const body = '';
      
      ajax.send_request(ajax.allowed_request_methods.GET, base_path, headers, query_params, body, callback, true);
    }
  };
  
  return result;
})();

export const phrases = (() =>
{
  const base_path = '/phrases';
  
  const result =
  {
    get: function(filter_word_id, page_number, page_size, callback)
    {
      if (isNaN(filter_word_id))
      {
        filter_word_id = null;
      }
      else
      {
        filter_word_id = parseInt(filter_word_id);
      }
      
      if (isNaN(page_number))
      {
        page_number = 1;
      }
      else
      {
        page_size = parseInt(page_size);
      }
      
      if (isNaN(page_size))
      {
        page_size = 'all';
      }
      else
      {
        page_size = parseInt(page_size);
      }
      
      const headers = {};
      const query_params = (() =>
      {
        let result = 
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
      const body = '';
      
      ajax.send_request(ajax.allowed_request_methods.GET, base_path, headers, query_params, body, callback, true);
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
      if (isNaN(word_id))
      {
        word_id = null;
      }
      else
      {
        word_id = parseInt(word_id);
      }
      
      if (word_part === undefined)
      {
        word_part = null;
      }
      
      if (word_part !== null)
      {
        word_part = '' + word_part;
      }
      
      if (isNaN(page_number))
      {
        page_number = 1;
      }
      else
      {
        page_number = parseInt(page_number);
      }
      
      if (isNaN(page_size))
      {
        page_size = 100;
      }
      else
      {
        page_size = parseInt(page_size);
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
  //   if (status_code < 200 || 300 <= status_code || !('phrases' in parsed_body))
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