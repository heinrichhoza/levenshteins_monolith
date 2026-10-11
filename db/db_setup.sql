CREATE DATABASE IF NOT EXISTS levenshteins_monolith;

USE levenshteins_monolith;

DROP USER IF EXISTS 'levenshtein'@'%';
CREATE USER 'levenshtein'@'%' IDENTIFIED BY $USER_PASSWORD;

DROP USER IF EXISTS 'leven_calculator'@'%';
CREATE USER 'leven_calculator'@'%' IDENTIFIED BY $CALC_PASSWORD;

CREATE TABLE words
(
  id MEDIUMINT UNSIGNED NOT NULL PRIMARY KEY auto_increment,
  word TEXT NOT NULL,
  UNIQUE(word),
  INDEX(word),
  matchable BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE TABLE phrases
(
  id MEDIUMINT UNSIGNED NOT NULL PRIMARY KEY auto_increment,
  max_calculated_distance TINYINT UNSIGNED NOT NULL DEFAULT 0,
);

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
  idx TINYINT UNSIGNED
);

CREATE TABLE distances
(
  id MEDIUMINT UNSIGNED NOT NULL PRIMARY KEY auto_increment,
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
  INDEX(source_phrase_id, distance, target_phrase_id),
  ignores_spaces BOOLEAN NOT NULL DEFAULT TRUE
);

CREATE TABLE statuses
(
  id TINYINT UNSIGNED NOT NULL PRIMARY KEY,
  name VARCHAR(10) NOT NULL
);

INSERT INTO statuses (id, name) VALUES (0, 'requested'), (1, 'in progress'), (2, 'done');

CREATE TABLE requests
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
  runtime BIGINT DEFAULT NULL
);