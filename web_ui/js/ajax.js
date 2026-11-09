import { util } from './util.js';

const get_value = function(_current, _default)
{
  if (_current === undefined || _current === null)
    return _default;
  
  return _current;
};

const default_protocol = 'https';
const base_url = 'ttrpg.repercussivegaming.center'; // This can be changed to the base dir for whatever project is using this file; rel_path will be relative to this.

const _get_partial_url = function(port, rel_path, query_params)
{
  if ((typeof query_params) !== 'object')
  {
    query_params = {}
  }
  
  let url_query_params = ''
  
  for (const param in query_params)
  {
    const value = query_params[param];
    if (value === null || value === undefined)
    {
      continue;
    }
    
    url_query_params += encodeURIComponent(param) + '=' + encodeURIComponent(value) + '&';
  }
  url_query_params = url_query_params.substring(0, url_query_params.length - 1);
  
  if (url_query_params.length > 0)
  {
    url_query_params = '?' + url_query_params;
  }
  
  return '//' + base_url + ':' + port + '/' + rel_path + url_query_params;
};

const _get_full_url = function(port, rel_path, query_params)
{
  return default_protocol + ':'  + _get_partial_url(port, rel_path, query_params);
};

const access_control_allow_origin_name = 'Access-Control-Allow-Origin';
const content_type_name = 'Content-Type';

let _requests = [];
const _request_obj = function(method, port, rel_path, headers, query_params, body, async, callback, parse_body)
{
  this.callback     = callback;
  this._xml_request = new XMLHttpRequest();
  this.index        = _requests.length;
  
  let self = this;
  
  async  = get_value(async,  false);
  
  let path = _get_partial_url(port, rel_path, query_params);
  this.full_path = _get_full_url(port, rel_path, query_params);
  
  this._xml_request.open(method, path, async);
  
  let found_content_type = false;
  for (const name in headers)
  {
    if (name.toLowerCase() === access_control_allow_origin_name.toLowerCase())
    {
      continue;
    }
    
    const val = headers[name];
    
    found_content_type = found_content_type || (name.toLowerCase() === content_type_name.toLowerCase());
    
    this._xml_request.setRequestHeader(name, val);
  }
  
  if (!found_content_type)
  {
    this._xml_request.setRequestHeader(content_type_name, 'application/x-www-form-urlencoded');
  }
  
  this._xml_request.setRequestHeader(access_control_allow_origin_name, '*');
  
  if (async)
  {
    self._xml_request.addEventListener('readystatechange', (event) =>
    {
      _requests[self.index] = null;
      if (self._xml_request.readyState != 4)
      {
        return;
      }
      
      const status = self._xml_request.status;
      
      self.raw_body = self._xml_request.responseText;
      
      self.parsed_body = null;
      if (parse_body)
      {
        if (self.raw_body.length == 0)
        {
          self.parsed_body = {};
        }
        else
        {
          try
          {
            self.parsed_body = JSON.parse(self.raw_body);
            util.urldecode_object(self.parsed_body, true);
          }
          catch (error)
          {
            util.message.set('invalid json: ' + self.raw_body, true);
          }
        }
      }
      
      self.callback(status, self.raw_body, self.parsed_body);
    });
    
    /*
    self._xml_request.addEventListener('error', (event) =>
    {
      
    });
    */
  }
  
  this._xml_request.send(body);
  
  if (async)
  {
    return;
  }
  
  while (this._xml_request.readyState != 4) {}
  
  self.raw_body = self._xml_request.responseText;
  self.parsed_body = null;
  if (parse_body)
  {
    const _json = (self.raw_body.length == 0 ? '{}' : self.raw_body);
    
    self.parsed_body = JSON.parse(_json);
    
    util.urldecode_object(self.parsed_body);
  }
}

// send_request (at the bottom of this file) is probly the most (and only) useful function here.  there's a comment there that describes how to use it.
export const ajax = (function()
{
  const _requests = [];
  const result =
  {
    allowed_request_methods:
    {
      DELETE: 'DELETE',
      GET: 'GET',
      HEAD: 'HEAD',
      OPTIONS: 'OPTIONS',
      PATCH: 'PATCH',
      POST: 'POST',
      PUT: 'PUT'
    },
    get_partial_url: _get_partial_url,
    get_full_url: _get_full_url,
    get_base_url: function()
    {
      return default_protocol + '://' + base_url;
    },
    load_view: null,
    send_request: null
  };
  
  /**
   * sends a request to base_path+rel_path (where base_path is defined above (see my comment), and is empty right now) and either returns the reponse or calls on_load_fn with the response
   * 
   * @param method the request method ("GET" by default; can be "POST", "PUT" or "DELETE")
   * @param port the port to use
   * @param rel_path the path relative to base_path (as defined above)
   * @param headers headers to send with the request
   * @param query_params query parameters to send with the request
   * @param async if true, this method won't return anything; instead it'll call callback function with 3 arguments: the status code, the raw response body, and the parsed response body (which will be null if the parse_body argument isn't true).  if async false, this method won't finish until the response has come back, at which point, it'll return an object with a status_code property, a raw_body property and a parse_body property (which will be null if the parse_body argument isn't true).
   * @param callback the function to call when the response comes back if async is true
   * @param parse_body if true, this function will try to parse the response body; otherwise, it'll leave the parsed response body as null.
   * 
   * @return nothing if async is true; an object with a status_code property, a raw_body property and a parsed_body property if async is false
   */
  result.send_request = function(method, port, rel_path, headers, query_params, body, async, callback, parse_body)
  {
    if ((typeof method) !== 'string' || !(method in ajax.allowed_request_methods))
    {
      method = 'GET';
    }
    
    if ((typeof headers) !== 'object')
    {
      headers = {}
    }
    
    if (!('accept' in headers))
    {
      headers.accept = 'application/json';
    }
    
    if ((typeof query_params) !== 'object')
    {
      query_params = {}
    }
    
    if (async !== true)
    {
      async = false;
    }
    
    if ((typeof callback) !== 'function')
    {
      callback = function(status_code, raw_body, parsed_body) {};
    }
    
    if (parse_body !== true)
    {
      parse_body = false;
    }
    
    const _request = new _request_obj(method, port, rel_path, headers, query_params, body, async, callback, parse_body);
    _requests[_requests.length] = _request;
    
    if (async)
    {
      return;
    }
    
    const response =
    {
      status_code: _request._xml_request.status,
      raw_body: _request.raw_body,
      parsed_body: _request.parsed_body
    };
    
    return response;
  };
  
  return result;
})();