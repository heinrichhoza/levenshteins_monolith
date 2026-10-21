# wat
this is a tool that, given a source phrase and a maximum edit distance N, finds all English phrases with edit distance N or less from the source phrase.  that edit distance is called the [Levenshtein distance](https://en.wikipedia.org/wiki/Levenshtein_distance), after the Soviet mathematician Vladmir Levenshtein.

# motivation
this was motivated by a magic item or a d&amp;d campaign that allowed a spell-caster or a spell-caster's ally to change a spell's effect by altering the name by adding, removing or replacing up to 8 letters in the spell's name. that made me want to list out all phrases within edit distance 8 of spell names.

# computations
the process of computing all phrases within edit distance N of a source phrase runs in exponential time with respect to N. because of that, i wanted to let that process run in the background and write results to a database where i can index them and optmize lookup times so that they're more reasonably viewable.

# other implementation notes
this runs on top of my [dockered lamp stack](https://github.com/heinrichhoza/dockered_lamp).  however, i moved the api's Dockerfile to `api/docker/Dockerfile` so that i could include another Dockerfile for the compute image (in `cli/docker`).

# running the service
i'm keeping notes here on what works for running this; this is mostly for myself, but, on the off chance that you want to run your own instance, this may be useful.

## the ui
i'm not a ui dev.  copy the ui onto a box that's running Apache 2.4 and point it at whatever subdirectory you copied the ui to.

## building docker images
with the Dockerfiles move to subdirectories, use `docker build`'s `-f` option to specify which container you want to use; i.e., for the api container, run `docker build --tag lm_api -f api/docker/Dockerfile .`, or, for the computator image, run `docker build --tag lm_comp cli/docker/Dockerfile .`.

# to do
* write a ui.
* filter close phrases. the number of phrases that are "close" to a source phrase grows quickly with respect to edit distance, so i want to use NLTK to filter them down based on whether they're grammatical, noun phrases, etc.