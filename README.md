# WhatsApp Group Guard

A small guard/service that connects to a WhatsApp MCP server and performs
automated moderation in groups where the bot is an admin. Features:

- Rate-limits users per day and optionally deletes messages that exceed limits.
- Detects and deletes forwarded messages.
- Detects advertising content (heuristic: keywords, URLs, phone numbers) and deletes it.
- Summarizes long messages using the OpenAI API (optional).

This project uses an MCP server to interact with WhatsApp endpoints. The
repository references `msaelices/whatsapp-mcp-server` (installed from git)
in `requirements.txt` as an example server; you may also clone that repo
into the workspace and point `AppConfig.whatsapp_mcp_server_path` to its
`main.py`.

## Requirements

- Python 3.10+
- Install dependencies:

```powershell
python -m pip install -U pip
python -m pip install -r .\requirements.txt
```

## Environment variables

Create a `.env` file or set environment variables in your environment. The
following are used by components in this project:

- `WHATSAPP_MCP_SERVER_PATH` - path to the MCP server script if you run a local copy (optional). If not provided, edit `main.py` to set `AppConfig`.
- `OPENAI_API_KEY` - required if you enable the summarizer feature.
- `GREENAPI_INSTANCE_ID` - Green API instance ID (for `infra/green_api_client.py`).
- `GREENAPI_TOKEN` - Green API token.

Example `.env`:

```
OPENAI_API_KEY=sk-...
GREENAPI_INSTANCE_ID=123456
GREENAPI_TOKEN=abcdefg
```

## Running the guard

Edit `main.py` or provide environment/config values so `AppConfig` points
to the MCP server. The simplest way to run locally (with the example
MCP server cloned at `./whatsapp-mcp-server`) is:

```powershell
# from the repo root
python .\main.py
```

If you installed the `msaelices/whatsapp-mcp-server` package from git, ensure
the `whatsapp_mcp_server_path` in `AppConfig` points to the installed script
or package entrypoint.

## Green API integration

`infra/green_api_client.py` provides a small async client using `httpx`.
It expects an endpoint style like:

```
{base_url}/waInstance{instance_id}/{method}/{token}
```

Adjust the `base_url` or methods if your provider uses a different path.

## Notes & Next steps

- The current `RateLimitStore` is in-memory. For production, replace it
	with a Redis or DB-backed store to share state across processes.
- The ad detector is heuristic-based and may produce false positives.
	Consider integrating a moderation ML model or a hosted content-moderation
	API for better accuracy.

If you want, I can:

- Add a Redis-backed `RateLimitStore` and update `requirements.txt`.
- Implement a Green API client wrapper tuned to the exact endpoints you use.
- Add a small example that shows how to run the MCP server and test the bot.
