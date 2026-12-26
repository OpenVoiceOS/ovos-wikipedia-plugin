# ovos-wikipedia-plugin

<!-- agent-hint
covers: what the plugin does, install, the config keys, one Python example and the entry points
source: ovos_wikipedia/__init__.py, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

[![PyPI](https://img.shields.io/pypi/v/ovos-wikipedia-plugin)](https://pypi.org/project/ovos-wikipedia-plugin/)

This [OpenVoiceOS](https://github.com/OpenVoiceOS) plugin answers questions from Wikipedia. It has a
retrieval engine that a persona can use, and an agent toolbox with a `search_wikipedia` tool. The
plugin needs internet access and no API key. For a voice skill that uses this engine, see
[ovos-skill-wikipedia](https://github.com/OpenVoiceOS/ovos-skill-wikipedia).

## Install

```bash
uv pip install --prerelease=allow ovos-wikipedia-plugin
```

The plugin needs a prerelease of `ovos-plugin-manager`, so the command needs `--prerelease=allow`.
Install the package in the environment of the program that loads it. Then restart that program.

A persona needs `ovos-persona` 0.9.0a17 or later, which is a prerelease:

```bash
uv pip install --prerelease=allow "ovos-persona>=0.9.0a17" ovos-wikipedia-plugin
```

## Configuration

The plugin has no `mycroft.conf` section of its own. The program that loads the plugin gives it a
config dictionary. For a persona, write this file as `~/.config/ovos_persona/wikibot.json`.
`~/.config/ovos_persona` is the default persona directory.

```json
{
  "name": "WikiBot",
  "handlers": ["ovos-wikipedia-plugin"],
  "ovos-wikipedia-plugin": {
    "keyword_extractor": "ovos-rake-keyword-extractor"
  }
}
```

The keyword extractor in this file comes from a second package:

```bash
uv pip install RAKEkeywords
```

All keys are optional.

| Key | Default | Effect |
| --- | --- | --- |
| `extractive_qa` | not set | Name of an `opm.agents.extractive_qa` plugin. It takes one passage from each article introduction. |
| `reranker` | not set | Name of an `opm.agents.reranker` plugin. It replaces the scores, but the order stays the Wikipedia search order, and a result can get the score of a different page ([#55](https://github.com/OpenVoiceOS/ovos-wikipedia-plugin/issues/55)). |
| `keyword_extractor` | not set | Name of an `opm.keywords` plugin. When a search finds no page, the engine searches for the longest keyword. |
| `lang` | the session language | Language of a call that gives no `lang` argument. A persona and the skill always give the session language, so the key has no effect there. |

[ovos-skill-wikipedia](https://github.com/OpenVoiceOS/ovos-skill-wikipedia) gives its skill settings
to the engine, so `extractive_qa`, `reranker` and `keyword_extractor` apply there. This needs
`ovos-skill-wikipedia` 0.8.17a1 or later, which is a prerelease.

## Example

```python
from ovos_wikipedia import WikipediaRetrievalEngine

engine = WikipediaRetrievalEngine()

for result in engine.search("Ada Lovelace", lang="en"):
    print(result.title, result.conf)
    print(result.short_summary or result.summary)

for text, score in engine.query("who was Ada Lovelace", lang="en", k=3):
    print(score, text)
```

The text comes from live Wikipedia pages, so the output changes with the pages.

## Plugin entry points

| Group | Name | Class |
| --- | --- | --- |
| `opm.agents.retrieval` | `ovos-wikipedia-plugin` | `WikipediaRetrievalEngine` |
| `opm.agents.toolbox` | `ovos-wikipedia-tools` | `WikipediaToolbox` |

## Documentation

| Page | What you get there |
| --- | --- |
| [Search](docs/search.md) | How a query becomes a result, the result fields and the sub-plugins |
| [Agent toolbox](docs/toolbox.md) | The `search_wikipedia` tool in an agent loop, from Python and on the messagebus |
| [Docker image](docs/docker.md) | A persona server that answers from Wikipedia |
| [OpenVoiceOS technical manual](https://openvoiceos.github.io/beta-technical-manual/agent-plugins-reference/) | The entry of this plugin in the agent plugin reference |

## License

Apache-2.0, as `pyproject.toml` declares it.
