import { jobs as job_api } from './api.js';

import { controls } from 'https://lorelid.net/js/controls.php';
import { util } from 'https://lorelid.net/js/util.php';

const content = document.getElementById('content');
const refresh_interval_ms = 30 * 1000;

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

let job_lists = null;
let refresh_timeout = null;
let has_active_jobs = false;

let stats_content = null;
let stats_request_number = 0;
let completed_job_count = null;

const escape_html = (text) =>
{
  // & is escaped first so that the entities added for < and > aren't escaped again.
  return ('' + text).replaceAll('&', '&amp;').replaceAll('<', '&lt;').replaceAll('>', '&gt;');
};

const get_status_id = (job) =>
{
  // a job's status is an object (e.g. { status_id: 0, status_name: 'requested' }) whose status_id matches one of the keys of job_api.statuses.
  if (job.status === null || (typeof job.status) !== 'object' || !util.validators.is_a_number(job.status.status_id))
  {
    return null;
  }
  
  return util.value_parsers.parse_int(job.status.status_id);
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

const get_area_visibility = () =>
{
  // a refresh rebuilds every area, so remember which ones the user had hidden or shown.
  const visibility = {};
  
  for (const status_id in job_api.statuses)
  {
    const area_content = document.getElementById('status_' + status_id + '_content');
    
    if (area_content !== null)
    {
      visibility[status_id] = (area_content.style.display !== 'none');
    }
  }
  
  return visibility;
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
    refresh_timeout = setTimeout(load_jobs, refresh_interval_ms);
  }
};

const show_jobs = (jobs) =>
{
  const jobs_by_status = {};
  
  for (const job of jobs)
  {
    const status_id = get_status_id(job);
    
    if (!(status_id in jobs_by_status))
    {
      jobs_by_status[status_id] = [];
    }
    
    jobs_by_status[status_id].push(job);
  }
  
  const visibility = get_area_visibility();
  
  job_lists.replaceChildren();
  
  // areas are separated by an extra line break, so one goes before every area except the first.
  let area_count = 0;
  const append_area = (area_parent) =>
  {
    if (area_count > 0)
    {
      job_lists.appendChild(document.createElement('br'));
    }
    
    job_lists.appendChild(area_parent);
    area_count++;
  };
  
  if (jobs.length === 0)
  {
    job_lists.appendChild(document.createTextNode('there are no jobs yet.'));
  }
  
  for (const status_id in job_api.statuses)
  {
    if (!(status_id in jobs_by_status))
    {
      continue;
    }
    
    const status_jobs = jobs_by_status[status_id];
    const title = job_api.statuses[status_id] + ' (' + status_jobs.length + ')';
    const area = controls.get_hideable_area('status_' + status_id, title, (status_id in visibility ? visibility[status_id] : true));
    
    area.content.appendChild(create_job_table(status_jobs));
    append_area(area.parent);
  }
  
  // jobs whose status isn't one of the known ones still get listed so that nothing goes missing.
  if (null in jobs_by_status)
  {
    const area = controls.get_hideable_area('status_unknown', 'unknown status (' + jobs_by_status[null].length + ')', true);
    
    area.content.appendChild(create_job_table(jobs_by_status[null]));
    append_area(area.parent);
  }
  
  has_active_jobs = jobs.some((job) => active_status_ids.has(get_status_id(job)));
  
  // the statistics only cover completed jobs and take a while to calculate, so they're only reloaded when that number changes.
  const new_completed_job_count = jobs.filter((job) => get_status_id(job) === completed_status_id).length;
  
  if (completed_job_count !== null && new_completed_job_count !== completed_job_count)
  {
    load_stats();
  }
  
  completed_job_count = new_completed_job_count;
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

const load_jobs_callback = (status_code, raw_body, parsed_body) =>
{
  // whatever happens, keep refreshing if the last successful load had active jobs.
  try
  {
    if (util.get_error_message(status_code, raw_body, parsed_body) !== null)
    {
      return;
    }
    
    // the api returns every job as a plain list.
    if (!Array.isArray(parsed_body))
    {
      util.message.set('job error: ' + raw_body, true);
      return;
    }
    
    show_jobs(parsed_body);
  }
  finally
  {
    schedule_refresh();
  }
};

const load_jobs = () =>
{
  refresh_timeout = null;
  job_api.get(null, load_jobs_callback);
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
    load_jobs();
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
    // jobs.get always returns every job, so the page groups them by status itself.
    job_lists = document.createElement('div');
    
    content.appendChild(job_lists);
    content.appendChild(document.createElement('br'));
    content.appendChild(create_stats_area());
    content.appendChild(document.createElement('br'));
    content.appendChild(create_submit_form());
    
    load_jobs();
    load_stats();
  }
};