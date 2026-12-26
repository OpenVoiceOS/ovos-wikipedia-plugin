# ovos-wikipedia-plugin documentation

<!-- agent-hint
covers: the list of documentation pages
source: ovos_wikipedia/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: README.md
-->

Get answers from Wikipedia in an OpenVoiceOS persona or agent. To install and configure the plugin,
read the [README](../README.md).

```mermaid
flowchart LR
    P[Persona] --> E[WikipediaRetrievalEngine]
    A[Agent loop] --> T[WikipediaToolbox]
    T --> E
    E --> W[Wikipedia]
```

| Page | What you get there |
| --- | --- |
| [Search](search.md) | How a query becomes a result, the result fields and the sub-plugins |
| [Agent toolbox](toolbox.md) | The `search_wikipedia` tool in an agent loop, from Python and on the messagebus |
| [Docker image](docker.md) | A persona server that answers from Wikipedia |
