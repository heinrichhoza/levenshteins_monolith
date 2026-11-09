# CLAUDE.md

Guidance for working in this repository. See `README.md` for what the project does (given a source phrase and a max edit distance N, find every English phrase within Levenshtein distance N of it).

## Layout

All Python lives in `api/`. Imports are relative to `api/` (e.g. `from logic.words import get_words`), so run things from inside `api/`. The database schema and seed data are in `db/`.

The project has two parts that share code:

1. **Web interface (HTTP API)**: a WSGI app (`api/index.py`, served by `mod_wsgi-express`; see `api/run.sh` and `api/docker/Dockerfile`).
2. **Command line interface / job processor**: `api/job_processor_entry.py` plus `api/cli_interface/`. It polls for `REQUESTED` jobs, computes close phrases, and saves the results (see `api/cli_interface/docker/Dockerfile`).

### The web interface's three layers

- **Interface layer (`api/interface/`)**: turns HTTP requests into Python values (path params, query params, body), calls the logic layer, and wraps results in a `Response`. It's HTTP-only; the CLI doesn't use it.
- **Logic layer (`api/logic/`)**: the shared business logic, used by **both** the web interface and the CLI. Argument validation and domain rules belong here.
- **DAO layer (`api/dao/`)**: turns Python objects into database rows and back (MySQL via `pymysql`; connections come from `dao/mysql_utils.get_cursor`). SQL belongs only here.

Calls go interface → logic → dao. Don't skip the logic layer or put SQL outside `dao/`. The CLI should also go through `logic/` instead of calling `dao/` directly.

### Supporting packages

- `models/`: domain objects (`models/lm.py`: `Word`, `Phrase`, `Job`, `Status`), HTTP types (`models/http.py`), and serialization factories (`models/factories/`).
- `exceptions/http_base.py`: HTTP exceptions that become error responses.
- `util/infrastructure/`: config loading, logging, routing (`http_path.py`), serde, and pagination (`PageInfo`).
- `util/levenshtein/`: query-param definitions for the API's endpoints.
- `config/`: copy `default.main.conf` to `main.conf` and fill in the values. `dao/mysql_utils.py` also reads `db_port`.

### Adding an HTTP endpoint

Routing follows the folder structure under `api/interface/`. Each folder with an `index.py` is one path. A path parameter is a folder named `__<name>__<type>__`, where type is `bool`, `float`, `int`, or `str`. In `index.py`:

- Write a private handler with exactly five parameters: `_get(environment:dict, headers:dict, path_params:dict, query_params:dict, body) -> Response`.
- Expose it as a module-level variable named after the HTTP method (`get`, `post`, `put`, `patch`, `delete`), set to `EndpointData(handler, EndpointHelp(...) or None, {allowed MIME types}, default MIME type)`.

There are no automated tests.

## Code style

Match the existing code exactly:

- **Two-space indentation.**
- **Blank lines inside an indented block keep the block's indentation.** A blank line in a function body has two spaces, a blank line in a nested block has four, and so on. Only blank lines at module level are empty. Don't let your editor strip this whitespace.
- **No spaces around the colon in parameter type hints**: `def get_words(word_part:str = None, page_info:PageInfo = default_page_info) -> tuple[list[Word], int]:`. Defaults have spaces around `=`, and `->` has a space on each side.
- Type-hint parameters and return values.
- Use single quotes for strings. Both `%` formatting and f-strings are used.
- Comments are lowercase, written as sentences.
- Files have no trailing newline at end of file.
- **Imports**: project-module imports come first, sorted alphabetically by module. Standard-library and third-party imports follow after a blank line. Long import lists continue with a backslash, one name per line:
  ```python
  from exceptions.http_base import \
    BadRequestException, \
    MethodNotAllowedException
  ```
- **Multi-line call or literal**: a backslash after the name, then the opening bracket on its own line, at the same indentation:
  ```python
  get = EndpointData \
  (
    _get,
    None,
    { HTTPMIMETypes.APPLICATION_JSON, HTTPMIMETypes.APPLICATION_YAML },
    HTTPMIMETypes.APPLICATION_YAML
  )
  ```
- Single-line dict and set literals have spaces inside the braces: `{ word.word: word for word in words }`.
- Related assignments often line up their `=` (and other tokens) in columns, e.g. `select_clause = ...` / `from_clause   = ...`.
- **Argument validation**: collect problems in a `grievances` list, then raise them together:
  ```python
  grievances = []
  
  if not isinstance(include_words, bool):
    grievances.append('the "include words" flag must be a boolean.')
  
  if len(grievances) > 0:
    raise TypeError('\n'.join(grievances))
  ```
- Pass keyword arguments to project functions (`get_words(word_part=word_part, page_info=page_info)`).
- Wrap DB access in `with get_cursor() as cursor:` and build SQL from named clause variables (`select_clause`, `from_clause`, `where_clause`, ...) joined with `'\n'`, using `%s` placeholders and an `args` tuple.