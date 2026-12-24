# Installing KPort MCP (for Cline and other AI agents)

KPort is a hosted, public MCP server. Nothing needs to be built, and **no API key or account is required**.

## Option 1 — remote server (preferred)

Add this entry to `cline_mcp_settings.json` (or your client's MCP config):

```json
{
  "mcpServers": {
    "kport": {
      "type": "streamableHttp",
      "url": "https://kport.ai/mcp",
      "disabled": false,
      "autoApprove": []
    }
  }
}
```

## Option 2 — local stdio bridge

If the client only supports stdio servers, use the npm package (Node 18+):

```json
{ "mcpServers": { "kport": { "command": "npx", "args": ["-y", "kport-mcp"] } } }
```

or the Python package (`uvx` or `pip install kport-mcp`):

```json
{ "mcpServers": { "kport": { "command": "uvx", "args": ["kport-mcp"] } } }
```

## Check it works

Call `kport_intro` (no arguments), then for example `kport_weather` with `{"place": "Seoul"}` or
`kport_korean_age` with `{"birth": "1990-05-17"}`. Use `kport_search` to find a Korean official service or API.

Inputs are not stored. Privacy: https://kport.ai/privacy · Contact: hello@kport.ai
