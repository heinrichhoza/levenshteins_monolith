from models.lm import Job, Phrase, Word
from logic.jobs import get_jobs, save_job

def display_jobs():
  jobs = get_jobs(include_words=True)
  for job in jobs:
    print(job)

def submit_jobs():
  spell_names = ['alarm', 'armor of agathys', 'bless', 'calm emotions', 'charm person', 'confounding shadows', 'cure wounds', 'divine smite', 'druidcraft', 'eldritch blast', 'faerie fire', 'find steed', 'hellish rebuke', 'heroism', 'hex', 'lesser restoration', 'longstrider', 'minor illusion', 'misty step', 'pass without trace', 'phantasmal force', 'shield', 'shield of faith', 'shining smite', 'thunderous smite', 'warding bond', 'wotuns retribution', 'wrathful smite']
  
  for spell_name in spell_names:
    tokens = spell_name.split(' ')
    words = [Word(None, token) for token in tokens]
    
    for i in range(4):
      job = Job(None, Phrase(None, words, None, None), i + 1)
      save_job(job)

if __name__ == '__main__':
  submit_jobs()
  display_jobs()