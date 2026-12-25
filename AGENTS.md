# AGENTS.md

This repository is an OpenVoiceOS plugin that answers from Wikipedia. It ships a retrieval engine and
an agent toolbox. The user documentation is in `README.md` and [`docs/`](docs/index.md).

## Map

| Path | Content |
| --- | --- |
| `ovos_wikipedia/__init__.py` | `WikipediaRetrievalEngine`, `WikipediaResult`, `WikipediaToolbox` and the tool schemas |
| `ovos_wikipedia/version.py` | Version block that the release workflows write |
| `pyproject.toml` | Dependencies, the `test` extra and the two plugin entry points |
| `test/unittests/` | Unit tests with mocked HTTP requests |
| `test/end2end/` | Persona pipeline test with `ovoscope`, where `search` is a stub |
| `Dockerfile` | Persona server image, which installs the plugin from PyPI |
| `docs/check_examples.py` | Compares the documentation tables with the source |

## Setup and test

```bash
uv venv
uv pip install --python .venv/bin/python --prerelease=allow -e '.[test]' 'ruff<0.16'
.venv/bin/pytest test/unittests
.venv/bin/pytest test/end2end
.venv/bin/ruff check .
python3 docs/check_examples.py
```

- `.github/workflows/build-tests.yml` installs the `test` extra and runs `pytest` on `test`.
- `.github/workflows/coverage.yml` runs `pytest` on `test/` with coverage of `ovos_wikipedia`.
- `.github/workflows/ovoscope.yml` installs `ovos-core` and runs `pytest` on `test/end2end/`.
- `.github/workflows/lint.yml` runs `ruff check` with a `ruff` release below 0.16.
- `.github/workflows/opm-check.yml` checks that OpenVoiceOS finds the plugin entry points.

## Rules that tests enforce

- `WikipediaToolbox.toolbox_id` is `ovos-wikipedia-tools`, equal to the entry point name.
- `WikipediaToolbox` accepts `config` and `bus`. The persona server creates it with both.
- With a `bus`, the toolbox answers the discover and call messages.
- `search()` takes only the first part of the language code.
- `search()` sets `short_summary` on the first result only.
- `query()` has `k=1` as default and accepts `units`.
- A page whose title matches the question scores more than 0.5, in upper or lower case. A common
  query answer needs that score.

## Rules

- Do not edit `ovos_wikipedia/version.py`. The release workflows write it.
- Open pull requests against `dev`.
- When you change an entry point, a config key, a result field, a method signature or the
  `Dockerfile`, run `python3 docs/check_examples.py` and update the page that it names.
