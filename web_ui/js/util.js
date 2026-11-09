export const util =
{
  cookie: (() =>
  {
    let keys = null;
    const load_keys = () =>
    {
      if (keys != null)
      {
        return;
      }
      
      keys = new Set([]);
      for (const key in cookie)
      {
        keys.add(key);
      }
    };
    
    const cookie = (() =>
    {
      const result = {};
      const tokens = document.cookie.split('; ');
      
      for (const i in tokens)
      {
        const idx = tokens[i].indexOf('=');
        
        if (idx == -1)
        {
          const key = tokens[i];
          result[key] = null;
          continue;
        }
        
        const key = tokens[i].substring(0, idx);
        const val = tokens[i].substring(idx + 1);
        
        // chrome isn't honoring my cookie expiry, but it'll let me set empty values.
        if (val.length == 0)
        {
          result[key] = null;
          continue;
        }
        
        result[key] = val;
      }
      
      return result;
    })();
    
    const result =
    {
      keys:
      {
      },
      get_keys: function()
      {
        load_keys();
        return keys;
      },
      has_key: function(key)
      {
        load_keys();
        return keys.has(key);
      },
      get_value: function(key)
      {
        if (!(key in cookie))
        {
          return null;
        }
        
        return cookie[key];
      },
      set_value: function(key, value)
      {
        cookie[key] = value;
        document.cookie = key + '=' + value + '; expires=31 Dec ' + ((new Date()).getFullYear() + 5) + ' 12:00:00 UTC; domain=audioid.xyz; path=/'
      },
      delete_value: function(key)
      {
        if (key in cookie)
        {
          delete cookie[key];
        }
        
        // chrome at least doesn't seem to honor these expiration dates.  /-:
        document.cookie = key + '=; expires=Thu, 01 Jan 1970 00:00:00 GMT; domain=audioid.xyz; path=/'
        document.cookie = key + '=; expires=Thu, 01 Jan 1970 00:00:00 GMT; domain=audioid.xyz; path='
      },
      parse_from_cookie: (() =>
      {
        const ident = x => x;
        return function(base_key, skip_properties, property_parser_funcs)
        {
          const result = {};
          
          for (const key in base_key)
          {
            if (skip_properties.includes(key))
            {
              continue;
            }
            
            const parser_func = (key in property_parser_funcs ? property_parser_funcs[key] : ident);
            
            result[key] = parser_func(util.cookie.get_value(base_key[key]));
          }
          
          return result;
        };
      })(),
      save_to_cookie: function(object, base_key, skip_properties)
      {
        for (let key in object)
        {
          if (skip_properties.includes(key))
          {
            continue;
          }
          
          let cookie_key = base_key + '.' + key;
          
          if ((typeof object[key]) === 'object')
          {
            let skip_sub_properties = [];
            for (let i in skip_properties)
            {
              if (!skip_properties.startsWith(key))
              {
                continue;
              }
              
              let old_prop = skip_properties[i];
              let new_prop = old_prop.substr(key.length + 1);
              
              skip_sub_properties.push(new_prop);
            }
            util.cookie.save_to_cookie(object[key], cookie_key, skip_sub_properties);
            continue;
          }
          
          util.cookie.set_value(cookie_key, object[key].toString());
        }
      }
    };
    
    return result;
  })(),
  
  get_days_per_month: (() =>
  {
    const days_per_month = {};
    days_per_month[ 1] = 31;
    
    days_per_month[ 3] = 31;
    days_per_month[ 4] = 30;
    days_per_month[ 5] = 31;
    days_per_month[ 6] = 30;
    days_per_month[ 7] = 31;
    days_per_month[ 8] = 31;
    days_per_month[ 9] = 30;
    days_per_month[10] = 31;
    days_per_month[11] = 30;
    days_per_month[12] = 31;
    
    return function(month_number, year)
    {
      if (month_number in days_per_month)
      {
        return days_per_month[month_number];
      }
      
      if (month_number !== 2 || isNaN(year))
      {
        return null;
      }
      
      if (year % 400 == 0)
      {
        return 29;
      }
      
      if (year % 4 == 0 && year % 100 != 0)
      {
        return 29;
      }
      
      return 28;
    };
  })(),
  
  get_error_message: (status_code, raw_body, parsed_body, post) =>
  {
    if (200 <= status_code && status_code < 300)
    {
      return null;
    }
    
    if (post !== false)
    {
      post = true;
    }
    
    let message = raw_body;
    
    if ('message' in parsed_body)
    {
      message = util.urldecode_text_component(parsed_body.message);
      if (status_code < 400 || 500 <= status_code)
      {
        message = 'error (' + status_code + '): ' + message;
      }
    }
    else
    {
      message = util.urldecode_text_component(message);
    }
    
    if (post)
    {
      util.message.set(message, true);
    }
    
    return message;
  },
  
  is_array: function(object)
  {
    return Array.isArray(object);
  },
  
  // returns true if it is a DOM node
  is_node: function(object)
  {
    if ((typeof Node) === 'object')
    {
      return object instanceof Node
    }
    
    return object && (typeof object) === 'object' && (typeof object.nodeType) === 'number' && (typeof object.nodeName) === 'string';
  },
  
  // returns true if it is a DOM element
  is_element: function(object)
  {
    if ((typeof HTMLElement) === 'object')
    {
      return object instanceof HTMLElement;
    }
    
    return object && (typeof object) === 'object' && object !== null && object.nodeType === 1 && (typeof object.nodeName) === 'string';
  },
  
  is_setlike: function(object)
  {
    if ((typeof object) !== 'object')
    {
      return false;
    }
    
    if (!('size' in object) || (typeof object.size) !== 'number')
    {
      return false;
    }
    
    if (!('has' in object)  || (typeof object.has)  !== 'function')
    {
      return false;
    }
    
    if (!('keys' in object) || (typeof object.keys) !== 'function')
    {
      return false;
    }
    
    return true;
  },
  
  message: (() =>
  {
    const border_error_color = '#FF0000';
    const border_message_color = '#AAFF80';
    
    const text_error_color = '#FFAA30';
    const text_message_color = '#AAFF80';
    
    const default_clear_after = 60;
    
    let message_div = null;
    
    const load_div = () =>
    {
      if (message_div !== null)
      {
        return;
      }
      
      message_div = document.getElementById('message');
    };
    
    const clear_div = () =>
    {
      load_div();
      message_div.style.borderWidth = '0px';
      message_div.innerText = '';
      message_div.remove_all_children();
    };
    
    const set_div_style = (is_error) =>
    {
      if (is_error !== false)
      {
        is_error = true;
      }
      
      message_div.style.borderWidth = '1px';
      
      let border_color = border_message_color;
      let text_color = text_message_color;
      if (is_error)
      {
        border_color = border_error_color;
        text_color = text_error_color;
      }
      message_div.style.borderColor = border_color;
      message_div.style.color = text_color;
    };
    
    const result =
    {
      set: function(message, is_error, clear_after)
      {
        if (is_error !== false)
        {
          is_error = true;
        }
        
        if ((typeof clear_after) !== 'number' && clear_after !== null)
        {
          clear_after = default_clear_after;
        }
        
        if (clear_after !== null)
        {
          clear_after *= 1000;
        }
        
        load_div();
        
        if (message.length == 0)
        {
          clear_div();
        }
        else
        {
          set_div_style(is_error);
        }
        
        message_div.innerText = message;
        
        if (clear_after !== null)
        {
          setTimeout(clear_div, clear_after);
        }
      },
      
      list: function(messages, is_error, clear_after)
      {
        if (is_error !== false)
        {
          is_error = true;
        }
        
        if ((typeof clear_after) !== 'number' && clear_after !== null)
        {
          clear_after = default_clear_after;
        }
        
        if (clear_after !== null)
        {
          clear_after *= 1000;
        }
        
        load_div();
        
        let should_clear = true;
        
        let ul = document.createElement('ul');
        ul.style.margin = '0px';
        ul.style.paddingTop = '0px';
        ul.style.paddingRight = '0px';
        ul.style.paddingBottom = '0px';
        
        for (let i in messages)
        {
          if ((typeof messages[i]) !== 'string')
          {
            continue;
          }
          
          if (messages[i].length > 0)
          {
            should_clear = false;
          }
          
          let li = document.createElement('li');
          li.innerText = messages[i];
          ul.appendChild(li);
        }
        
        clear_div();
        if (!should_clear)
        {
          set_div_style(is_error);
          message_div.appendChild(ul);
          
          if (clear_after !== null)
          {
            setTimeout(clear_div, clear_after);
          }
        }
      }
    };
    
    return result;
  })(),
  
  print_callback_result(status_code, raw_body, parsed_body)
  {
    const is_error       = (status_code < 200 || 300 <= status_code);
    const is_bad_request = (400 <= status_code && status_code < 500);
    
    let message = raw_body;
    if ((typeof parsed_body) === 'object' && 'message' in parsed_body)
    {
      message = parsed_body.message;
    }
    
    if (is_error && !is_bad_request)
    {
      message = 'error (' + status_code + '): ' + message;
    }
    
    util.message.set(message, is_error);
  },
  
  simple_jsonify: function(input)
  {
    if (input === null || input === undefined)
    {
      return 'null';
    }
    
    if ((typeof input) === 'string')
    {
      return '"' + input + '"';
    }
    
    if ((typeof input) !== 'object')
    {
      return '' + input;
    }
    
    if (Array.isArray(input))
    {
      let result = '[ ';
      
      for (let key in input)
      {
        result += input[key] + ', ';
      }
      
      return result.substring(0, result.length - 2) + ' ]';
    }
    
    let result = '{ ';
    for (let key in input)
    {
      let val = input[key];
      
      result += '"' + key + '": ' + util.simple_jsonify(val) + ', '
    }
    result = result.substring(0, result.length - 2) + ' }';
    
    return result;
  },
  
  time:
  {
    get_utc_now_ms: function()
    {
      const utc_str     = new Date().toISOString();
      const year        = utc_str.substring( 0,  4);
      const month       = utc_str.substring( 5,  7);
      const day         = utc_str.substring( 8, 10);
      const hour        = utc_str.substring(11, 13);
      const minute      = utc_str.substring(14, 16);
      const second      = utc_str.substring(17, 19);
      const millisecond = utc_str.substring(21, 24);
      return Date.UTC(year, month, day, hour, minute, second, millisecond);
    }
  },
  
  url: (() =>
  {
    let url = new URL(window.location.toString());
    
    const result =
    {
      get: function()
      {
        return window.location.href;
      },
      
      get_page: null,
      set_page: function(page, query_params)
      {
        let new_url = url.protocol + '//' + url.host;
        if (page.length > 0)
        {
          new_url += '/' + page + '.php';
        }
        
        url = new URL(new_url);
        
        util.url.query_params.set_all(query_params, true);
      },
      
      query_params:
      {
        /**
         * @param query_str the query string to get the parameter value from
         * @param param_name the name of the parameter whose value to get
         * @return the string value associated with the given parameter name, or null if the parameter name wasn't found
         */
        get: function(param_name)
        {
          if (!url.has(param_name))
          {
            return null;
          }
          
          return url.searchParams.get(param_name);
        },
        
        /**
         * @param param_name the name of the parameter whose value to set or add
         * @param new_value the new value of the parameter in question
         * @return the modified query string.  (leaves the original in tact.)
         */
        set: function(param_name, new_value, add_it)
        {
          if ((typeof add_it) !== 'boolean')
          {
            add_it = true;
          }
          
          if (add_it || url.searchParams.has(param_name))
          {
            url.searchParams.set(param_name, new_value);
          }
          
          window.history.replaceState('', '', url.toString());
          
          return url.searchParams.toString();
        },
        
        set_all: function(query_params, nuke_old_params, set_window_url)
        {
          if ((typeof nuke_old_params) !== 'boolean')
          {
            nuke_old_params = false;
          }
          
          if ((typeof set_window_url) !== 'boolean')
          {
            set_window_url = true;
          }
          
          for (const key of url.searchParams.keys())
          {
            url.searchParams.delete(key);
          }
          
          for (const key in query_params)
          {
            url.searchParams.set(key, query_params[key]);
          }
          
          if (set_window_url)
          {
            window.history.replaceState('', '', url.toString());
          }
        },
        
        remove: function(param_name)
        {
          url.searchParams.delete(param_name);
          window.history.replaceState('', '', url.toString());
          
          return url.searchParams.toString();
        }
      }
    };
    
    return result;
  })(),
  
  urldecode_object: function(object, in_place)
  {
    if (in_place !== false)
    {
      in_place = true;
    }
    
    if ((typeof object) !== 'object')
    {
      return null;
    }
    
    let result = {};
    for (let key in object)
    {
      let value = object[key];
      if ((typeof value) === 'string')
      {
        value = util.urldecode_text_component(value);
        
        if (in_place)
        {
          object[key] = value;
        }
      }
      else if ((typeof value) === 'object')
      {
        value = util.urldecode_object(object[key], in_place);
      }
      
      if (!in_place)
      {
        result[key] = value;
      }
    }
    
    return in_place ? null : result;
  },
  
  urldecode_text_component: function(encoded_text)
  {
    var result = encoded_text.replaceAll('+', ' ');
    return decodeURIComponent(result);
  },
  
  urlencode_text_component: function(decoded_text)
  {
    return encodeURIComponent(decoded_text);
  },
  
  validators:
  {
    is_valid_email: (() =>
    {
      // shamelessly copied from https://emailregex.com/
      // note that, as of 2025-11-07, that site won't let you in if you're running an ad blocker, but, using firefox's web developer tools, you can delete the element that contains the message that says that and then use the site normally.
      const matcher = /^(([^<>()\[\]\\.,;:\s@"]+(\.[^<>()\[\]\\.,;:\s@"]+)*)|(".+"))@((\[[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}\.[0-9]{1,3}])|(([a-zA-Z\-0-9]+\.)+[a-zA-Z]{2,}))$/;
      
      return (input) =>
      {
        const found = input.match(matcher);
        return found !== null && found[0] === input;
      };
    })()
  },
  
  value_parsers:
  {
    parse_bool: (() =>
    {
      let true_strings  = new Set(['yes', 'true' ]);
      let false_strings = new Set(['no',  'false'])
      
      return function(value)
      {
        let _val = value.toString().toLowerCase();
        
        if (Number.isInteger(_val))
        {
          return util.value_parsers.parse_int(_val) != 0;
        }
        
        if (true_strings.has(_val))
        {
          return true;
        }
        
        if (false_strings.has(_val))
        {
          return false;
        }
        
        return null;
      };
    })(),
    parse_float: parseFloat,
    parse_int: parseInt
  }
};