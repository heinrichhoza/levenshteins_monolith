from exceptions.http_base import BadRequestException
from models.factories import phrase_factory
from models.http import HTTPMIMETypes
from models.lm import Job, Status
from util.levenshtein.util import get_int_or_none

from json import loads as parse_json
from json.decoder import JSONDecodeError

from xmltodict import parse as parse_xml
from xml.parsers.expat import ExpatError as XMLDecoderError

from yaml import load as parse_yaml, SafeLoader
from yaml.scanner import ScannerError as YAMLDecoderError

_raw_text_error = 'the raw text to deserialize a job from must be a string.'
def build_from_raw_text(raw_text:str, content_type:HTTPMIMETypes = HTTPMIMETypes.TEXT_PLAIN) -> Job:
  grievances = []
  
  if not isinstance(raw_text, str):
    grievances.append(_raw_text_error)
  
  if not isinstance(content_type, HTTPMIMETypes):
    grievances.append('content type must be a HTTPMIMEType.')
  
  if len(grievances) > 0:
    raise TypeError('\n'.join(grievances))
  
  if content_type == HTTPMIMETypes.TEXT_PLAIN:
    return build_from_plain_text(raw_text)
  
  if content_type == HTTPMIMETypes.APPLICATION_JSON:
    return build_from_json(raw_text)
  
  if content_type == HTTPMIMETypes.APPLICATION_XML:
    return build_from_xml(raw_text)
  
  if content_type in (HTTPMIMETypes.APPLICATION_YAML, HTTPMIMETypes.APPLICATION_X_YAML):
    return build_from_yaml(raw_text)
  
  raise ValueError('can\'t deserialize a user from %s.' % (content_type,))

def build_from_plain_text(raw_text:str) -> Job:
  default_job_id = None
  phrase = phrase_factory.build_from_props(raw_text)
  default_requested_distance = 8
  
  return Job(default_job_id, phrase, default_requested_distance)

def build_from_json(raw_text:str) -> Job:
  if not isinstance(raw_text, str):
    raise TypeError(_raw_text_error)
  
  props = dict()
  try:
    props = parse_json(raw_text)
  except JSONDecodeError as e:
    raise BadRequestException(f'couldn\'t parse a job from the json \'{raw_text}\'.  ({str(e)})')
  
  return build_from_props(props)

def build_from_xml(raw_text: str) -> Job:
  if not isinstance(raw_text, str):
    raise TypeError(_raw_text_error)
  
  props = dict()
  try:
    props = parse_xml(raw_text)
  except XMLDecoderError as e:
    raise BadRequestException(f'couldn\'t parse a job from the xml "{raw_text}.  ({str(e)})')
  
  return build_from_props(props)

def build_from_yaml(raw_text: str) -> Job:
  if not isinstance(raw_text, str):
    raise TypeError(_raw_text_error)
  
  props = dict()
  try:
    props = parse_yaml(raw_text, Loader=SafeLoader)
  except YAMLDecoderError as e:
    raise BadRequestException(f'couldn\'t parse a job from this yaml:\n{raw_text}\n\nerror: {str(e)}')
  
  return build_from_props(props)

def build_from_props(props:dict) -> Job:
  job_id = get_int_or_none(props, ['id', 'job_id'], 'an id')
  
  phrase = None
  if 'phrase' in props:
    raw_phrase = props['phrase']
    phrase = phrase_factory.build_from_props(raw_phrase)
  
  status = Status.REQUESTED
  if 'status' in props:
    status = props['status']
  
  requested_distance  = get_int_or_none(props, ['requested_distance', 'distance'], 'a distance')
  calculation_runtime = get_int_or_none(props, ['calculation_runtime'], 'a runtime')
  storage_runtime     = get_int_or_none(props, ['storage_runtime'    ], 'a runtime')
  total_runtime       = get_int_or_none(props, ['total_runtime'      ], 'a runtime')
  
  return Job(job_id, phrase, requested_distance, status, calculation_runtime, storage_runtime, total_runtime)