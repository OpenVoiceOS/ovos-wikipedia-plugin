# Agent toolbox

<!-- agent-hint
covers: the search_wikipedia tool, its use in an agent loop, from Python and on the messagebus
source: ovos_wikipedia/__init__.py, test/unittests/test_wikipedia_solver.py
generated: no
verify: python3 docs/check_examples.py
see: docs/docker.md
-->

`WikipediaToolbox` lets an LLM agent search Wikipedia. Its entry point name is
`ovos-wikipedia-tools`, in the group `opm.agents.toolbox`.

## The tool

| Tool | Arguments | Result |
| --- | --- | --- |
| `search_wikipedia` | `query` (`str`), `lang` (`str`) | `results`, a list of `(title, summary)` pairs |

The two arguments are required. The tool returns a maximum of 3 pairs. Each summary is the plain
text of the article introduction. The [search page](search.md) tells you how the engine finds the
pages.

## In an agent loop

This persona uses the ReAct loop of
[ovos-agentic-loop](https://github.com/OpenVoiceOS/ovos-agentic-loop) with an OpenAI-compatible
server.

```bash
uv pip install --prerelease=allow ovos-persona ovos-agentic-loop ovos-openai-plugin ovos-wikipedia-plugin
```

```json
{
  "name": "ResearchAgent",
  "handlers": ["ovos-react-loop"],
  "ovos-react-loop": {
    "brain": "ovos-chat-openai-plugin",
    "ovos-chat-openai-plugin": {
      "api_url": "http://localhost:11434/v1"
    },
    "toolboxes": ["ovos-wikipedia-tools"]
  }
}
```

Set the model and the key of your server as
[ovos-openai-plugin](https://github.com/OpenVoiceOS/ovos-openai-plugin) tells you.

To configure the toolbox, add an `ovos-wikipedia-tools` block next to `toolboxes`. The block takes
the keys of the [README config table](../README.md#configuration). The tool always gives its `lang`
argument to the engine, so the `lang` key has no effect there.

## From Python

```python
from ovos_wikipedia import WikipediaToolbox

toolbox = WikipediaToolbox()
output = toolbox.call_tool("search_wikipedia", {"query": "Ada Lovelace", "lang": "en"})

for title, summary in output.results:
    print(title)
    print(summary)
```

## On the messagebus

A toolbox that you create with a `bus` argument answers these messages:

| Message | Data | Response data |
| --- | --- | --- |
| `ovos.persona.tools.discover` | none | `tools`, `toolbox_id` |
| `ovos.persona.tools.ovos-wikipedia-tools.call` | `name`, `kwargs` | `result` or `error`, `toolbox_id` |

The response topic is the message topic with `.response` at the end.

`ovos-plugin-manager` 3.0.1a1 adds the shared topic `ovos.persona.tools.call`. The data of that
message is `toolbox_id`, `name` and `kwargs`, and only the toolbox that `toolbox_id` names answers.
Release 1.1.2a5 of this plugin does not accept `ovos-plugin-manager` 3, so with that release the
toolbox answers only the two topics in the table.

## Over MCP

[ovos-persona-server](https://github.com/OpenVoiceOS/ovos-persona-server), installed with its `mcp`
extra and started with `--mcp`, serves the tools of the installed toolboxes, and `search_wikipedia` is
one of them. The [Docker image](docker.md) starts the server with this flag.

---
[← Prev](search.md) · [Home](index.md) · [Next →](docker.md)
