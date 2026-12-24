"""KPort MCP — Korea tools for AI agents (https://kport.ai).

Runs a local stdio MCP server that forwards every message to the hosted KPort server
(https://kport.ai/mcp, no key, no sign-up). Also a small command line:

    kport-mcp                      # stdio MCP server (put this in your MCP client config)
    kport-mcp list                 # list tools
    kport-mcp call weather place=부산
    kport-mcp call salary amount=50000000
"""
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request

__version__ = "1.0.0"
ENDPOINT = os.environ.get("KPORT_MCP_URL", "https://kport.ai/mcp")
UA = f"kport-mcp-python/{__version__}"


class Bridge:
    def __init__(self, url=ENDPOINT):
        self.url = url
        self.session = None
        self.proto = None

    def send(self, msg):
        """POST one JSON-RPC message; return a list of response messages (empty for notifications)."""
        headers = {"Content-Type": "application/json", "Accept": "application/json, text/event-stream",
                   "User-Agent": UA}
        if self.session:
            headers["Mcp-Session-Id"] = self.session
        if self.proto:
            headers["Mcp-Protocol-Version"] = self.proto
        req = urllib.request.Request(self.url, data=json.dumps(msg).encode(), headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                sid = r.headers.get("Mcp-Session-Id")
                if sid:
                    self.session = sid
                body = r.read().decode("utf-8", "replace")
                ctype = r.headers.get("Content-Type", "")
        except urllib.error.HTTPError as e:
            if "id" not in msg:
                return []
            return [{"jsonrpc": "2.0", "id": msg["id"],
                     "error": {"code": -32000, "message": f"KPort HTTP {e.code}: {e.read()[:300].decode('utf-8', 'replace')}"}}]
        except Exception as e:  # network down etc.
            if "id" not in msg:
                return []
            return [{"jsonrpc": "2.0", "id": msg["id"], "error": {"code": -32000, "message": f"KPort unreachable: {e}"}}]
        if msg.get("method") == "initialize":
            try:
                self.proto = json.loads(body)["result"]["protocolVersion"]
            except Exception:
                pass
        if not body.strip():
            return []
        if "text/event-stream" in ctype:
            out, data = [], []
            for line in body.splitlines() + [""]:
                if line.startswith("data:"):
                    data.append(line[5:].lstrip())
                elif not line and data:
                    out.append(json.loads("\n".join(data)))
                    data = []
            return out
        res = json.loads(body)
        return res if isinstance(res, list) else [res]


def serve():
    b = Bridge()
    out = sys.stdout
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except ValueError:
            out.write(json.dumps({"jsonrpc": "2.0", "id": None, "error": {"code": -32700, "message": "Parse error"}}) + "\n")
            out.flush()
            continue
        msgs = msg if isinstance(msg, list) else [msg]
        for m in msgs:
            if "method" not in m:  # responses from the client (e.g. to pings) — nothing to forward
                continue
            for r in b.send(m):
                out.write(json.dumps(r, ensure_ascii=False) + "\n")
                out.flush()


def _rpc(b, method, params=None, i=[0]):
    i[0] += 1
    res = b.send({"jsonrpc": "2.0", "id": i[0], "method": method, "params": params or {}})
    if not res:
        sys.exit("no response")
    if "error" in res[0]:
        sys.exit(res[0]["error"].get("message"))
    return res[0]["result"]


def _value(v):
    try:
        return json.loads(v)
    except ValueError:
        return v


def cli(argv):
    b = Bridge()
    _rpc(b, "initialize", {"protocolVersion": "2025-06-18", "capabilities": {},
                           "clientInfo": {"name": "kport-mcp-cli", "version": __version__}})
    if argv[0] == "list":
        for t in _rpc(b, "tools/list")["tools"]:
            print(f"{t['name'].removeprefix('kport_'):28} {t.get('title', '')}")
        return
    if argv[0] == "call" and len(argv) >= 2:
        name = argv[1] if argv[1].startswith("kport_") else "kport_" + argv[1]
        args = dict(a.split("=", 1) for a in argv[2:] if "=" in a)
        res = _rpc(b, "tools/call", {"name": name, "arguments": args})
        for c in res.get("content", []):
            if c.get("type") == "text":
                print(c["text"])
        return
    print(__doc__)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stdin.reconfigure(encoding="utf-8")
    argv = sys.argv[1:]
    if not argv or argv[0] in ("serve", "stdio"):
        serve()
    elif argv[0] in ("-h", "--help", "help"):
        print(__doc__)
    elif argv[0] in ("-V", "--version"):
        print(__version__)
    else:
        cli(argv)


if __name__ == "__main__":
    main()
