import { jobs as job_api } from './api.js';

import { controls } from 'https://lorelid.net/js/controls.php';
import { util } from 'https://lorelid.net/js/util.php';

const content = document.getElementById('content');
const refresh_interval_ms = 30 * 1000;
const page_size = 50;

// jobs with these statuses are still being worked on, so the lists are refreshed while any exist.
const active_status_ids = new Set([ 0, 1 ]);
const completed_status_id = 2;

// each statistics cell shows these fields of a broken-down entry, in this order.
const stats_fields =
[
  { label: 'jobs',                     name: 'job_count',                is_average: false },
  { label: 'average calculation time', name: 'average_calculation_time', is_average: true  },
  { label: 'average storage time',     name: 'average_storage_time',     is_average: true  },
  { label: 'average total runtime',    name: 'average_total_runtime',    is_average: true  }
];

// one entry per status, each with its own hideable area, current page and request counter.
const status_lists = [];
let refresh_timeout = null;
let has_active_jobs = false;

let stats_content = null;
let stats_request_number = 0;
let stats_signature = null;

const escape_html = (text) =>
{
  // & is escaped first so that the entities added for < and > aren't escaped again.
  return ('' + text).replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;');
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

const create_cell = (text) =>
{
  const table_cell = document.createElement('td');
  table_cell.innerHTML = escape_html(text);
  
  return table_cell;
};

const create_job_table = (jobs) =>
{
  const job_table = document.createElement('table');
  
  const header_row = document.createElement('tr');
  for (const header_text of [ 'job id', 'phrase', 'requested distance' ])
  {
    const header_cell = document.createElement('th');
    header_cell.appendChild(document.createTextNode(header_text));
    header_row.appendChild(header_cell);
  }
  job_table.appendChild(header_row);
  
  for (const job of jobs)
  {
    const table_row = document.createElement('tr');
    
    const phrase_anchor = document.createElement('a');
    phrase_anchor.href = 'phrase.php?phrase_id=' + encodeURIComponent(job.phrase.id);
    phrase_anchor.innerHTML = escape_html(('' + job.phrase.full_phrase).replaceAll('+', ' '));
    
    const phrase_cell = document.createElement('td');
    phrase_cell.appendChild(phrase_anchor);
    
    table_row.appendChild(create_cell(job.id));
    table_row.appendChild(phrase_cell);
    table_row.appendChild(create_cell(job.requested_distance));
    
    job_table.appendChild(table_row);
  }
  
  return job_table;
};

const parse_job_page = (parsed_body) =>
{
  // a page of jobs is an object with a list of jobs and the total number of jobs with that status.
  if (parsed_body === null || (typeof parsed_body) !== 'object' || !Array.isArray(parsed_body['jobs']) || !util.validators.is_a_number(parsed_body['total_count']))
  {
    return null;
  }
  
  return { jobs: parsed_body['jobs'], total_count: util.value_parsers.parse_int(parsed_body['total_count']) };
};

const get_page_count = (total_count) =>
{
  return Math.max(1, Math.ceil(total_count / page_size));
};

const set_status_title = (status_list, total_count) =>
{
  // the title is the text before the area's show and hide links. the total is left off until it's known.
  if (status_list.title_node === null)
  {
    return;
  }
  
  let title = job_api.statuses[status_list.status_id];
  
  if (total_count !== null)
  {
    title += ' (' + total_count + ')';
  }
  
  status_list.title_node.nodeValue = title + ' [';
};

const create_page_navigation = (status_list, job_page) =>
{
  const navigation = document.createElement('div');
  const page_number = status_list.page_number;
  
  const go_to_page = (new_page_number) =>
  {
    status_list.page_number = new_page_number;
    load_status_list(status_list, after_page_change);
  };
  
  navigation.appendChild(document.createTextNode('[ '));
  
  if (page_number > 1)
  {
    navigation.appendChild(create_action_link('<<', () => go_to_page(page_number - 1)));
  }
  else
  {
    navigation.appendChild(document.createTextNode('<<'));
  }
  
  navigation.appendChild(document.createTextNode(' page ' + page_number + ' of ' + get_page_count(job_page.total_count) + ' '));
  
  if (page_number < get_page_count(job_page.total_count))
  {
    navigation.appendChild(create_action_link('>>', () => go_to_page(page_number + 1)));
  }
  else
  {
    navigation.appendChild(document.createTextNode('>>'));
  }
  
  navigation.appendChild(document.createTextNode(' ]'));
  
  return navigation;
};

const show_status_list = (status_list, job_page) =>
{
  const list_content = status_list.content;
  list_content.replaceChildren();
  
  if (job_page.jobs.length === 0)
  {
    list_content.appendChild(document.createTextNode('no jobs here at the moment'));
    return;
  }
  
  // page links are only shown when there's more than one page.
  if (get_page_count(job_page.total_count) === 1)
  {
    list_content.appendChild(create_job_table(job_page.jobs));
    return;
  }
  
  list_content.appendChild(create_page_navigation(status_list, job_page));
  list_content.appendChild(create_job_table(job_page.jobs));
  list_content.appendChild(create_page_navigation(status_list, job_page));
};

const show_list_error = (status_list) =>
{
  if (status_list.total_count !== null)
  {
    return;
  }
  
  status_list.content.replaceChildren();
  status_list.content.appendChild(document.createTextNode('the jobs couldn\'t be loaded.'));
};

const load_status_list = (status_list, on_done) =>
{
  // only the newest request's response is shown, in case a refresh and a page change overlap.
  const request_number = ++status_list.request_number;
  
  const callback = (status_code, raw_body, parsed_body) =>
  {
    if (request_number !== status_list.request_number)
    {
      on_done();
      return;
    }
    
    // the jobs already shown (if any) are left alone when a refresh fails.
    if (util.get_error_message(status_code, raw_body, parsed_body) !== null)
    {
      show_list_error(status_list);
      on_done();
      return;
    }
    
    const job_page = parse_job_page(parsed_body);
    
    if (job_page === null)
    {
      util.message.set('job error (' + job_api.statuses[status_list.status_id] + '): ' + raw_body, true);
      show_list_error(status_list);
      on_done();
      return;
    }
    
    // jobs move between statuses, so the current page can end up past the last one. go to the last page instead.
    if (job_page.jobs.length === 0 && status_list.page_number > get_page_count(job_page.total_count))
    {
      status_list.page_number = get_page_count(job_page.total_count);
      load_status_list(status_list, on_done);
      return;
    }
    
    status_list.has_jobs = (job_page.jobs.length > 0);
    status_list.total_count = job_page.total_count;
    
    set_status_title(status_list, job_page.total_count);
    show_status_list(status_list, job_page);
    on_done();
  };
  
  job_api.get(status_list.status_id, status_list.page_number, page_size, callback);
};

const get_stats_signature = () =>
{
  // the statistics only cover completed jobs and take a while to calculate, so they're only reloaded when the number of completed jobs changes.
  const completed_list = status_lists.find((status_list) => status_list.status_id === completed_status_id);
  
  return (completed_list === undefined ? null : completed_list.total_count);
};

const after_page_change = () =>
{
  has_active_jobs = status_lists.some((status_list) => active_status_ids.has(status_list.status_id) && status_list.has_jobs);
};

const after_all_lists_loaded = () =>
{
  after_page_change();
  
  const new_stats_signature = get_stats_signature();
  
  if (stats_signature !== null && new_stats_signature !== stats_signature)
  {
    load_stats();
  }
  
  stats_signature = new_stats_signature;
  
  schedule_refresh();
};

const schedule_refresh = () =>
{
  if (refresh_timeout !== null)
  {
    clearTimeout(refresh_timeout);
    refresh_timeout = null;
  }
  
  if (has_active_jobs)
  {
    refresh_timeout = setTimeout(load_all_lists, refresh_interval_ms);
  }
};

const load_all_lists = () =>
{
  // each list keeps its current page. the refresh timer is set again once every list has answered, whether or not it succeeded.
  refresh_timeout = null;
  let pending_count = status_lists.length;
  
  const on_done = () =>
  {
    pending_count--;
    
    if (pending_count === 0)
    {
      after_all_lists_loaded();
    }
  };
  
  for (const status_list of status_lists)
  {
    load_status_list(status_list, on_done);
  }
};

const create_status_areas = () =>
{
  const status_areas = document.createElement('div');
  
  for (const status_id in job_api.statuses)
  {
    const area_id = 'status_' + status_id;
    const area = controls.get_hideable_area(area_id, job_api.statuses[status_id], true);
    area.content.appendChild(document.createTextNode('loading...'));
    
    // the title's text node comes right before the show link, so the total can be added to it once it's known.
    const show_link = area.parent.querySelector('#' + area_id + '_show_link');
    const title_node = (show_link !== null && show_link.previousSibling !== null && show_link.previousSibling.nodeType === Node.TEXT_NODE ? show_link.previousSibling : null);
    
    // areas are separated by an extra line break.
    if (status_lists.length > 0)
    {
      status_areas.appendChild(document.createElement('br'));
    }
    
    status_areas.appendChild(area.parent);
    
    status_lists.push
    ({
      status_id: util.value_parsers.parse_int(status_id),
      content: area.content,
      page_number: 1,
      request_number: 0,
      has_jobs: false,
      total_count: null,
      title_node: title_node
    });
  }
  
  return status_areas;
};

const append_stats_lines = (element, stats) =>
{
  // the broken-down entries and the aggregated statistics share these fields, so both are shown the same way.
  for (let i = 0; i < stats_fields.length; i++)
  {
    const field = stats_fields[i];
    const value = stats[field.name];
    const display_value = (field.is_average ? Number(value).toFixed(2) : value);
    
    if (i > 0)
    {
      element.appendChild(document.createElement('br'));
    }
    
    element.appendChild(document.createTextNode(field.label + ': ' + display_value));
  }
};

const create_stats_cell = (entry) =>
{
  const table_cell = document.createElement('td');
  table_cell.style.verticalAlign = 'top';
  table_cell.style.paddingRight = '1em';
  
  if (entry === undefined)
  {
    table_cell.appendChild(document.createTextNode('[ no data ]'));
    return table_cell;
  }
  
  append_stats_lines(table_cell, entry);
  
  return table_cell;
};

const create_aggregated_stats = (aggregated_job_stats) =>
{
  const aggregated_div = document.createElement('div');
  
  aggregated_div.appendChild(document.createTextNode('all completed jobs:'));
  aggregated_div.appendChild(document.createElement('br'));
  append_stats_lines(aggregated_div, aggregated_job_stats);
  
  return aggregated_div;
};

const create_stats_header_cell = (text) =>
{
  const header_cell = document.createElement('th');
  header_cell.style.verticalAlign = 'top';
  header_cell.style.paddingRight = '1em';
  header_cell.appendChild(document.createTextNode(text));
  
  return header_cell;
};

const create_stats_table = (broken_down_job_stats) =>
{
  // entries are looked up by their own requested_distance and phrase_length fields rather than by their keys.
  const lookup = {};
  let min_distance = null;
  let max_distance = null;
  let min_length = null;
  let max_length = null;
  
  for (const distance_key in broken_down_job_stats)
  {
    for (const length_key in broken_down_job_stats[distance_key])
    {
      const entry = broken_down_job_stats[distance_key][length_key];
      const distance = util.value_parsers.parse_int(entry.requested_distance);
      const length = util.value_parsers.parse_int(entry.phrase_length);
      
      if (!(distance in lookup))
      {
        lookup[distance] = {};
      }
      
      lookup[distance][length] = entry;
      
      min_distance = (min_distance === null ? distance : Math.min(min_distance, distance));
      max_distance = (max_distance === null ? distance : Math.max(max_distance, distance));
      min_length   = (min_length   === null ? length   : Math.min(min_length,   length));
      max_length   = (max_length   === null ? length   : Math.max(max_length,   length));
    }
  }
  
  if (min_distance === null)
  {
    return null;
  }
  
  const stats_table = document.createElement('table');
  
  // one column per requested distance and one row per phrase length, from each minimum to each maximum.
  const header_row = document.createElement('tr');
  header_row.appendChild(create_stats_header_cell('phrase length'));
  
  for (let distance = min_distance; distance <= max_distance; distance++)
  {
    header_row.appendChild(create_stats_header_cell('distance ' + distance));
  }
  
  stats_table.appendChild(header_row);
  
  for (let length = min_length; length <= max_length; length++)
  {
    const table_row = document.createElement('tr');
    table_row.appendChild(create_stats_header_cell(length));
    
    for (let distance = min_distance; distance <= max_distance; distance++)
    {
      const entry = (distance in lookup ? lookup[distance][length] : undefined);
      table_row.appendChild(create_stats_cell(entry));
    }
    
    stats_table.appendChild(table_row);
  }
  
  return stats_table;
};

const show_stats_text = (text) =>
{
  stats_content.replaceChildren();
  stats_content.appendChild(document.createTextNode(text));
};

const load_stats = () =>
{
  // only the newest request's response is shown, in case a slow one finishes after a newer one.
  const request_number = ++stats_request_number;
  
  const callback = (status_code, raw_body, parsed_body) =>
  {
    if (request_number !== stats_request_number)
    {
      return;
    }
    
    if (status_code === 204)
    {
      show_stats_text('no jobs have been completed');
      return;
    }
    
    if (util.get_error_message(status_code, raw_body, parsed_body) !== null)
    {
      show_stats_text('the statistics couldn\'t be loaded.');
      return;
    }
    
    if (parsed_body === null || (typeof parsed_body) !== 'object' || !('broken_down_job_stats' in parsed_body))
    {
      util.message.set('job statistics error: ' + raw_body, true);
      show_stats_text('the statistics couldn\'t be loaded.');
      return;
    }
    
    const stats_table = create_stats_table(parsed_body['broken_down_job_stats']);
    
    if (stats_table === null)
    {
      show_stats_text('no jobs have been completed');
      return;
    }
    
    stats_content.replaceChildren();
    stats_content.appendChild(stats_table);
    
    if (parsed_body['aggregated_job_stats'] !== null && (typeof parsed_body['aggregated_job_stats']) === 'object')
    {
      stats_content.appendChild(document.createElement('br'));
      stats_content.appendChild(create_aggregated_stats(parsed_body['aggregated_job_stats']));
    }
  };
  
  job_api.stats(callback);
};

const create_stats_area = () =>
{
  const area = controls.get_hideable_area('job_stats', 'job runtime statistics', true);
  
  stats_content = area.content;
  show_stats_text('loading statistics...');
  
  return area.parent;
};

const create_submit_form = () =>
{
  const submit_form = document.createElement('form');
  
  const phrase_input = document.createElement('input');
  phrase_input.type = 'text';
  phrase_input.id = 'phrase_text';
  
  const phrase_label = document.createElement('label');
  phrase_label.htmlFor = phrase_input.id;
  phrase_label.appendChild(document.createTextNode('new phrase: '));
  
  const submit_button = document.createElement('input');
  submit_button.type = 'submit';
  submit_button.value = 'submit job';
  
  submit_form.appendChild(phrase_label);
  submit_form.appendChild(phrase_input);
  submit_form.appendChild(document.createTextNode(' '));
  submit_form.appendChild(submit_button);
  
  const submit_callback = (status_code, raw_body, parsed_body) =>
  {
    if (util.get_error_message(status_code, raw_body, parsed_body) !== null)
    {
      return;
    }
    
    util.message.set('the job was submitted.', false);
    phrase_input.value = '';
    
    // reload right away so that the new job shows up and the refresh timer starts if needed.
    load_all_lists();
  };
  
  // submitting the form sends the job in place instead of navigating. api.js checks the phrase for invalid characters.
  submit_form.addEventListener('submit', (event) =>
  {
    event.preventDefault();
    
    const phrase_text = phrase_input.value.trim();
    
    if (phrase_text.length === 0)
    {
      util.message.set('enter a phrase to submit.', true);
      return false;
    }
    
    job_api.submit(phrase_text, submit_callback);
    
    return false;
  });
  
  return submit_form;
};

export const jobs =
{
  load_page: (event) =>
  {
    // each status gets its own area, which fetches its own pages of jobs with the status_id parameter of jobs.get.
    content.appendChild(create_status_areas());
    content.appendChild(document.createElement('br'));
    content.appendChild(create_stats_area());
    content.appendChild(document.createElement('br'));
    content.appendChild(create_submit_form());
    
    load_all_lists();
    load_stats();
  }
};