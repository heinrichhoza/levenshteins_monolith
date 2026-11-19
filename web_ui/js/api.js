import { ajax_loader } from 'https://lorelid.net/js/ajax.php';

const ajax = ajax_loader.load_module('https', 'repercussivegaming.center', 10081);

export const phrases = (() =>
{
  const base_path = '/phrases';
  
  const result =
  {
    get: function(page_number, page_size, callback)
    {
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
      
      let headers = {};
      let query_params =
      {
        page_number: page_number,
        page_size: page_size
      }
      let body = '';
      
      return ajax.send_request(ajax.allowed_request_methods.GET, base_path, headers, query_params, body, callback, true);
    }
  };
  
  return result;
})();