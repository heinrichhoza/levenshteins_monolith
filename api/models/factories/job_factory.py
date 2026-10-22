from models.lm import Job

def build_from_raw_text(raw_text:str) -> Job:
  if not isinstance(raw_text, str):
    raise TypeError('raw_text must be a string.')
  
  raise NotImplementedError()