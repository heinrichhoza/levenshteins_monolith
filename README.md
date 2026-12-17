# wat
this is a tool that, given a source phrase and a maximum edit distance N, finds all English phrases with edit distance N or less from the source phrase.  that edit distance is called the [Levenshtein distance](https://en.wikipedia.org/wiki/Levenshtein_distance), after the Soviet mathematician Vladmir Levenshtein.

## motivation
this was motivated by a magic item or a d&amp;d campaign that allowed a spell-caster or a spell-caster's ally to change a spell's effect by altering the name by adding, removing or replacing up to 8 letters in the spell's name. that made me want to list out all phrases within edit distance 8 of spell names.

# computations
the process of computing all phrases within edit distance N of a source phrase runs in exponential time with respect to N. because of that, i wanted to let that process run in the background and write results to a database where i can index them and optmize lookup times so that they're more reasonably viewable.

# running the service
i'm keeping notes here on what works for running this; this is mostly for myself, but, on the off chance that you want to run your own instance, this may be useful.

# the UI
i'm not a UI dev.  copy the UI onto a box that's running Apache 2.4 and point it at whatever subdirectory you copied the UI to.

# the API
this runs on top of my [dockered lamp stack](https://github.com/heinrichhoza/dockered_lamp).  however, i moved the api's Dockerfile to `api/docker/Dockerfile` so that i could include another Dockerfile for the compute node (in `api/processor_interface/docker`).

it's a pretty basic data validation and management system. 

## the docker image
i'm keeping notes on building and running docker images here for my own sake - for when i completely forget about this repo and want to come back to it.

building the docker image:
```bash
cd /path/to/the/root/of/this/repo
docker image rm lm_api
docker build --tag lm_api -f api/docker/Dockerfile .`
```

running the docker image:
```bash
docker rm -f lm_api_1
docker run -d -p 8443:443 --name lm_api_1 lm_api
```

# the processor node
the API allows clients to submit jobs but doesn't actually calculate or store similar phrases because of the compute time and storage time required.  instead, the code that runs jobs runs in a separate Docker container and sits checking the queue of jobs every 30 seconds until one shows up.  I've been running two processor containers side-by-side.

once the computations and storage are done, the results are immediately available through the API.

## the docker image
building the docker image:
```bash
cd /path/to/the/root/of/this/repo
docker image rm lm_job_processor
docker build --tag lm_job_processor -f api/processor_interface/docker/Dockerfile .`
```

running the docker image:
```bash
docker rm -f lm_job_proc_1 lm_job_proc_2
docker run -d --name lm_job_proc_1 lm_job_processor
docker run -d --name lm_job_proc_2 lm_job_processor
```

note that these containers don't need any exposed ports because they only interact with the database - not any external clients.

# the database
this is currently running on the host box's mysql/mariadb instance.  i could probly dockerize it; see my notes in the to-do list below.

i separated the query that inserts words into its own SQL file because it's ~6MB of text, so the editor i was using to edit it was running slowly.  i ended up writing a python script to generate it from a list of words.

one thing to note is that, for a project like this, most pieces (e.g. the API and processor containers for this project) can be taken down and put back up without losing anything, but, if the database is lost, any user-submitted data is lost.  in this case, it's relatively easy to rebuild the database by writing a script to submit jobs given a list of phrases and a distance for each phrase.

# to do
i may or may not get around to doing these; if i do, it probly won't happen quickly.
* dockerize the database.
  * this should be doable even in a container that has minimal storage space by using the `--volume /path/to/actual/storage:/var/lib/mysql/levenshteins_monolith` option in the `docker run ...` command because MySQL stores all files for a particular database in a directory that belongs to the database.
  * i may do this one sooner rather than later to see if i can; it could be a good experiment for other projects.
* connect the API's database config to a password manager.
* improve computational efficiency.
  * first and foremost, i want to look at storage efficiency.  storage time seems to be the slow part of finding all phrases within edit distance N of a source phrase, so i'll have to retool my indexes a bit.  (i also don't want to slow down reads too much.)
  * i also want to look at the runtime of the code that calculates phrases given a source phrase and an edit distance.  i had Claude write and explain that and haven't put much more effort into optimizing it.
* improve the word list.
  * some of the words aren't on dictionary.com; i want to try to get a list of all English words from them.
* filter close phrases. the number of phrases that are "close" to a source phrase grows quickly with respect to edit distance.
  * i want to use NLTK to filter them down based on whether they're grammatical, noun phrases, etc.
  * i also want to dig into giving each word a score based on how common it is so that i can give each phrase a "minimum commonality" score and filter based on that. 