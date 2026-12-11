import { jobs as job_api } from './api.js';

import { controls } from 'https://lorelid.net/js/controls.php';
import { util } from 'https://lorelid.net/js/util.php';

const content = document.getElementById('content');
const refresh_interval_ms = 30 * 1000;

// jobs with these statuses are still being worked on, so the lists are refreshed while any exist.
const active_status_ids = new Set([ 0, 1 ]);

let job_lists = null;
let refresh_timeout = null;
let has_active_jobs = false;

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
    content.appendChild(create_submit_form());
    
    load_jobs();
  }
};