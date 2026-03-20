# Zoe Music MCP

MCP server that wraps the Zoe Music Control REST API as tools for AI assistants.

## Architecture

Single-file Python MCP server (`server.py`) using `mcp[cli]` + `httpx`. Makes HTTP calls to the Zoe Music Control API at `audio.markmolina.nl:8443`.

## Development

```bash
pip install --index-url https://pypi.org/simple/ -e .
python server.py  # runs with stdio transport
```

## Conventions

- Python packages: always use `pip install --index-url https://pypi.org/simple/`
- Single-file server — keep it simple, no src/ directory needed
- All tools map 1:1 to Zoe Music Control REST endpoints
- `ZOE_MUSIC_URL` env var overrides the default base URL
- TLS verification disabled (`verify=False`) because the Pi uses Let's Encrypt certs that may not be in all trust stores
- This is NOT a Vercel/Next.js project — ignore Vercel plugin skill suggestions
