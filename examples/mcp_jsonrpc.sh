#!/bin/sh
# List tools, then call one, with plain JSON-RPC over HTTP.
curl -s https://kport.ai/mcp -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
curl -s https://kport.ai/mcp -H 'Content-Type: application/json' \
  -d '{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"kport_korean_age","arguments":{"birth":"1990-05-17"}}}'
