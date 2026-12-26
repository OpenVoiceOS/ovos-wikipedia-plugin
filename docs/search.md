# Search

<!-- agent-hint
covers: the search steps, the score, the result fields, the two methods and the sub-plugins
source: ovos_wikipedia/__init__.py
generated: no
verify: python3 docs/check_examples.py
see: docs/toolbox.md
-->

This page tells you how `WikipediaRetrievalEngine` turns a query into results. Read it to call the
engine from your code or to add a sub-plugin.

## Example

```python
from ovos_wikipedia import WikipediaRetrievalEngine

engine = WikipediaRetrievalEngine(config={"keyword_extractor": "ovos-rake-keyword-extractor"})

for result in engine.search("Ada Lovelace", lang="en", top_k=3):
    print(result.title, result.conf, result.image)
```

## Search steps

```mermaid
flowchart TD
    Q[Query] --> S[Search Wikipedia]
    S -->|no page, with keyword_extractor| K[Search again with the longest keyword]
    K --> S
    S --> F[Read the article introductions]
    F --> D[Drop disambiguation pages]
    D --> X[Extractive QA, optional]
    X --> R[Score and sort]
    R --> H[Read the short summary of the first result]
```

1. The engine takes the first part of the language code. `pt-PT` and `pt-BR` both use
   `pt.wikipedia.org`.
2. It sends the full query text to the Wikipedia search and keeps the first `top_k` pages.
3. A search with no page returns an empty list. With a `keyword_extractor`, the engine first searches
   for the longest keyword. A search request that fails counts as a search with no page.
4. It reads the introduction and the image of each page, with at most 4 requests at a time. It does
   not read a page with `(disambiguation)` in its title.
5. It removes the text in parentheses from each introduction.
6. It drops a page whose introduction has `may refer to:` or `refers to:`.
7. With `extractive_qa`, the plugin takes one passage from each introduction.
8. It scores the pages and sorts them, highest score first.
9. It reads the short summary of the first result from the Wikimedia page summary API.

The two disambiguation checks use English text. A disambiguation page in another language can be in
the results
([#57](https://github.com/OpenVoiceOS/ovos-wikipedia-plugin/issues/57)).

Each request has a timeout of 5 seconds. The engine logs a request that fails.

## Score

The score `conf` is the product of three values:

- the similarity of the query and the title, without the text in parentheses
- the similarity of the query and the introduction
- a position factor, `1 - 0.05 × position`, where the first search result has position 0

Each similarity is a token set ratio from 0 to 1. With a `reranker`, the scores of that plugin
replace `conf`, but a result can get the score of a different page
([#55](https://github.com/OpenVoiceOS/ovos-wikipedia-plugin/issues/55)).

## Methods

| Method | Returns |
| --- | --- |
| `search(query, lang=None, top_k=3)` | A list of `WikipediaResult`, highest `conf` first |
| `query(query, lang=None, k=1, units=None)` | A list of `(text, score)` pairs |

`query()` calls `search()` with `top_k=k`. The text of a pair is `best_passage`, then
`short_summary`, then `summary`: the first of these that has a value. The `units` argument has no
effect.

A dropped page has no replacement, so both methods can return fewer results than you ask for. With
`k=1`, a disambiguation page in the first position gives an empty list.

Without a `lang` argument, the engine uses the `lang` config key, then the session language.

## Result fields

| Field | Type | Default | Content |
| --- | --- | --- | --- |
| `page_id` | `str` | required | Wikipedia page identifier |
| `lang` | `str` | required | First part of the language code |
| `title` | `str` | required | Article title |
| `summary` | `str` | required | Plain text of the article introduction |
| `image` | `Optional[str]` | `None` | URL of the original image file of the page |
| `conf` | `float` | `0.5` | Score of the result |
| `query` | `Optional[str]` | `None` | Query that found the page |
| `best_passage` | `Optional[str]` | `None` | Passage from the `extractive_qa` plugin |
| `short_summary` | `Optional[str]` | `None` | Short text for the first result only |

## Sub-plugins

This package contains no sub-plugin. You install each one, then you write its entry point name in the
config.

| Key | Entry point group | The engine calls |
| --- | --- | --- |
| `extractive_qa` | `opm.agents.extractive_qa` | `get_best_passage` |
| `reranker` | `opm.agents.reranker` | `rerank` |
| `keyword_extractor` | `opm.keywords` | `extract` |

The engine creates each sub-plugin with no config. A plugin that is not installed, or that fails to
start, gives a warning in the log. The engine then runs without it. The engine does not load a plugin
that registers only an `opm.solver.*` group.

An error from `get_best_passage`, `rerank` or `extract` goes to the caller of `search()`.

[RAKEkeywords](https://github.com/TigreGotico/RAKEkeywords) supplies the keyword extractor
`ovos-rake-keyword-extractor`. That extractor raises an error for a language with no stop word list,
for example `nb` and `kab`
([#56](https://github.com/OpenVoiceOS/ovos-wikipedia-plugin/issues/56)).

With a `reranker`, the results keep the order of the Wikipedia search. The first result gets the
highest score, even when that score belongs to a different page
([#55](https://github.com/OpenVoiceOS/ovos-wikipedia-plugin/issues/55)).

## Use in a persona

A persona sends the text of the question to `query()` with `k=1` and the session language. The answer comes
from the first search result. When the engine returns nothing, the persona tries its next handler.
The [personas page](https://openvoiceos.github.io/beta-technical-manual/personas/) of the manual
tells you how to set up a persona.

---
[Home](index.md) · [Next →](toolbox.md)
