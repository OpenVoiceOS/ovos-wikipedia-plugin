# Docker image

<!-- agent-hint
covers: the persona server image, how to run it and what it installs
source: Dockerfile, .github/workflows/docker.yml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

The image `ghcr.io/openvoiceos/ovos-wikipedia-plugin` runs
[ovos-persona-server](https://github.com/OpenVoiceOS/ovos-persona-server) with one persona,
`WikiBot`, that answers from Wikipedia. It needs internet access and no API key.

## Run it

```bash
docker run -p 8390:8337 ghcr.io/openvoiceos/ovos-wikipedia-plugin:dev
```

Then ask a question:

```bash
curl http://localhost:8390/openai/v1/models
curl http://localhost:8390/openai/v1/chat/completions \
    -H "Content-Type: application/json" \
    -d '{"model": "WikiBot", "messages": [{"role": "user", "content": "what is the capital of Portugal?"}]}'
```

The server also has an MCP endpoint at `http://localhost:8390/mcp`.

With Docker Compose:

```yaml
services:
  ovos-wikipedia-persona:
    image: ghcr.io/openvoiceos/ovos-wikipedia-plugin:dev
    ports:
      - "8390:8337"
    restart: unless-stopped
```

## What the image contains

The image starts from `python:3.14-slim` and listens on port 8337. It installs these packages from
PyPI:

- `ovos-persona>=0.9.0a9`
- `ovos-wikipedia-plugin`
- `ovos-persona-server[mcp]>=0.17.0a1`

The image does not install the code of your checkout. A local `docker build` also takes the plugin
from PyPI.

The persona file in the image is `/personas/wikibot.json`, with no sub-plugin:

```json
{
  "name": "WikiBot",
  "handlers": ["ovos-wikipedia-plugin"]
}
```

## How the image is published

The [docker workflow](../.github/workflows/docker.yml) publishes the `dev` tag on each push to the
`dev` branch. On a pull request that changes `Dockerfile`, `.dockerignore`, `pyproject.toml` or the
workflow, it builds the image and does not publish it.

---
[← Prev](toolbox.md) · [Home](index.md)
