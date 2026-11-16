DROP DATABASE IF EXISTS levenshteins_monolith;
CREATE DATABASE levenshteins_monolith;

USE levenshteins_monolith;

DROP USER IF EXISTS 'levenshtein'@'%';
CREATE USER 'levenshtein'@'%' IDENTIFIED BY $LEVENSHTEIN_PASSWORD;

DROP USER IF EXISTS 'leven_calculator'@'%';
CREATE USER 'leven_calculator'@'%' IDENTIFIED BY $LEVENSHTEIN_CALCULATOR_PASSWORD;

CREATE TABLE words
(
  id MEDIUMINT UNSIGNED NOT NULL PRIMARY KEY auto_increment,
  word VARCHAR(64) NOT NULL,
  UNIQUE(word),
  INDEX(word),
  matchable BOOLEAN NOT NULL DEFAULT FALSE,
  INDEX(matchable),
  INDEX(word, matchable)
);

GRANT INSERT ON levenshteins_monolith.words TO 'levenshtein'@'%';
GRANT SELECT ON levenshteins_monolith.words TO 'levenshtein'@'%';
GRANT INSERT ON levenshteins_monolith.words TO 'leven_calculator'@'%';
GRANT SELECT ON levenshteins_monolith.words TO 'leven_calculator'@'%';

CREATE TABLE phrases
(
  id MEDIUMINT UNSIGNED NOT NULL PRIMARY KEY auto_increment,
  max_calculated_distance TINYINT UNSIGNED NOT NULL DEFAULT 0,
  grammatical BOOLEAN DEFAULT NULL,
  INDEX(grammatical)
);

GRANT INSERT ON levenshteins_monolith.phrases TO 'levenshtein'@'%';
GRANT SELECT ON levenshteins_monolith.phrases TO 'levenshtein'@'%';
GRANT INSERT ON levenshteins_monolith.phrases TO 'leven_calculator'@'%';
GRANT SELECT ON levenshteins_monolith.phrases TO 'leven_calculator'@'%';
GRANT UPDATE ON levenshteins_monolith.phrases TO 'leven_calculator'@'%';

CREATE TABLE phrases_words
(
  phrase_id MEDIUMINT UNSIGNED NOT NULL,
  FOREIGN KEY (phrase_id)
    REFERENCES phrases(id)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  word_id MEDIUMINT UNSIGNED NOT NULL,
  FOREIGN KEY (word_id)
    REFERENCES words(id)
    ON DELETE CASCADE
    ON UPDATE CASCADE,
  idx TINYINT UNSIGNED NOT NULL
);

GRANT INSERT ON levenshteins_monolith.phrases_words TO 'levenshtein'@'%';
GRANT SELECT ON levenshteins_monolith.phrases_words TO 'levenshtein'@'%';
GRANT INSERT ON levenshteins_monolith.phrases_words TO 'leven_calculator'@'%';
GRANT SELECT ON levenshteins_monolith.phrases_words TO 'leven_calculator'@'%';

CREATE TABLE distances
(
  source_phrase_id MEDIUMINT UNSIGNED NOT NULL,
  FOREIGN KEY (source_phrase_id)
    REFERENCES phrases(id)
    ON UPDATE CASCADE
    ON DELETE CASCADE,
  distance MEDIUMINT UNSIGNED NOT NULL,
  target_phrase_id MEDIUMINT UNSIGNED NOT NULL,
  FOREIGN KEY (target_phrase_id)
    REFERENCES phrases(id)
    ON UPDATE CASCADE
    ON DELETE CASCADE,
  UNIQUE(source_phrase_id, target_phrase_id, ignores_spaces),
  INDEX(source_phrase_id, distance, target_phrase_id),
  ignores_spaces BOOLEAN NOT NULL DEFAULT FALSE
);

GRANT SELECT ON levenshteins_monolith.distances TO 'levenshtein'@'%';
GRANT INSERT ON levenshteins_monolith.distances TO 'leven_calculator'@'%';
GRANT SELECT ON levenshteins_monolith.distances TO 'leven_calculator'@'%';
GRANT DELETE ON levenshteins_monolith.distances TO 'leven_calculator'@'%';

CREATE TABLE statuses
(
  id TINYINT UNSIGNED NOT NULL PRIMARY KEY,
  name VARCHAR(12) NOT NULL
);

INSERT INTO statuses (id, name) VALUES (0, 'requested'), (1, 'in progress'), (2, 'done'), (3, 'abandoned');

GRANT SELECT ON levenshteins_monolith.statuses TO 'levenshtein'@'%';
GRANT SELECT ON levenshteins_monolith.statuses TO 'leven_calculator'@'%';

CREATE TABLE jobs
(
  id MEDIUMINT UNSIGNED NOT NULL PRIMARY KEY auto_increment,
  status_id TINYINT UNSIGNED NOT NULL DEFAULT 0,
  FOREIGN KEY (status_id)
    REFERENCES statuses(id)
    ON UPDATE CASCADE
    ON DELETE CASCADE,
  phrase_id MEDIUMINT UNSIGNED NOT NULL,
  FOREIGN KEY (phrase_id)
    REFERENCES phrases(id)
    ON UPDATE CASCADE
    ON DELETE CASCADE,
  requested_distance TINYINT DEFAULT NULL,
  ignore_spaces BOOLEAN NOT NULL DEFAULT FALSE,
  calculation_runtime BIGINT DEFAULT NULL,
  storage_runtime BIGINT DEFAULT NULL,
  total_runtime BIGINT DEFAULT NULL
);

GRANT INSERT ON levenshteins_monolith.jobs TO 'levenshtein'@'%';
GRANT SELECT ON levenshteins_monolith.jobs TO 'levenshtein'@'%';
GRANT INSERT ON levenshteins_monolith.jobs TO 'leven_calculator'@'%';
GRANT SELECT ON levenshteins_monolith.jobs TO 'leven_calculator'@'%';
GRANT UPDATE ON levenshteins_monolith.jobs TO 'leven_calculator'@'%';