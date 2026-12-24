#!/usr/bin/env node
// KPort MCP — Korea tools for AI agents (https://kport.ai).
// stdio MCP server that forwards every message to the hosted KPort server (no key, no sign-up).
//   npx -y kport-mcp                       stdio MCP server
//   npx -y kport-mcp list                  list tools
//   npx -y kport-mcp call weather place=부산
"use strict";
const VERSION = "1.0.0";
const URL_ = process.env.KPORT_MCP_URL || "https://kport.ai/mcp";
let session = null, proto = null;

async function send(msg) {
  const headers = { "Content-Type": "application/json", "Accept": "application/json, text/event-stream",
                    "User-Agent": `kport-mcp-node/${VERSION}` };
  if (session) headers["Mcp-Session-Id"] = session;
  if (proto) headers["Mcp-Protocol-Version"] = proto;
  const err = (m) => ("id" in msg ? [{ jsonrpc: "2.0", id: msg.id, error: { code: -32000, message: m } }] : []);
  let r, body;
  try {
    r = await fetch(URL_, { method: "POST", headers, body: JSON.stringify(msg), signal: AbortSignal.timeout(120000) });
    body = await r.text();
  } catch (e) { return err(`KPort unreachable: ${e.message}`); }
  if (!r.ok) return err(`KPort HTTP ${r.status}: ${body.slice(0, 300)}`);
  const sid = r.headers.get("mcp-session-id");
  if (sid) session = sid;
  if (!body.trim()) return [];
  let out;
  if ((r.headers.get("content-type") || "").includes("text/event-stream")) {
    out = []; let data = [];
    for (const line of body.split(/\r?\n/).concat([""])) {
      if (line.startsWith("data:")) data.push(line.slice(5).trimStart());
      else if (!line && data.length) { out.push(JSON.parse(data.join("\n"))); data = []; }
    }
  } else {
    const j = JSON.parse(body);
    out = Array.isArray(j) ? j : [j];
  }
  if (msg.method === "initialize" && out[0] && out[0].result) proto = out[0].result.protocolVersion || null;
  return out;
}

function serve() {
  let buf = "", chain = Promise.resolve();
  const write = (o) => process.stdout.write(JSON.stringify(o) + "\n");
  process.stdin.setEncoding("utf8");
  process.stdin.on("data", (chunk) => {
    buf += chunk;
    let i;
    while ((i = buf.indexOf("\n")) >= 0) {
      const line = buf.slice(0, i).trim();
      buf = buf.slice(i + 1);
      if (!line) continue;
      chain = chain.then(async () => {
        let msg;
        try { msg = JSON.parse(line); } catch { return write({ jsonrpc: "2.0", id: null, error: { code: -32700, message: "Parse error" } }); }
        for (const m of Array.isArray(msg) ? msg : [msg]) {
          if (!("method" in m)) continue;
          for (const r of await send(m)) write(r);
        }
      });
    }
  });
}

let n = 0;
async function rpc(method, params) {
  const res = await send({ jsonrpc: "2.0", id: ++n, method, params: params || {} });
  if (!res.length) throw new Error("no response");
  if (res[0].error) throw new Error(res[0].error.message);
  return res[0].result;
}

async function cli(argv) {
  await rpc("initialize", { protocolVersion: "2025-06-18", capabilities: {}, clientInfo: { name: "kport-mcp-cli", version: VERSION } });
  if (argv[0] === "list") {
    for (const t of (await rpc("tools/list")).tools) console.log(t.name.replace(/^kport_/, "").padEnd(28) + " " + (t.title || ""));
  } else if (argv[0] === "call" && argv[1]) {
    const name = argv[1].startsWith("kport_") ? argv[1] : "kport_" + argv[1];
    const args = {};
    for (const a of argv.slice(2)) { const k = a.indexOf("="); if (k > 0) args[a.slice(0, k)] = a.slice(k + 1); }
    const res = await rpc("tools/call", { name, arguments: args });
    for (const c of res.content || []) if (c.type === "text") console.log(c.text);
  } else help();
}

function help() {
  console.log(`kport-mcp ${VERSION} — Korea tools for AI agents (https://kport.ai)
  kport-mcp                         stdio MCP server
  kport-mcp list                    list tools
  kport-mcp call <tool> key=value   call a tool, e.g. kport-mcp call weather place=부산`);
}

const argv = process.argv.slice(2);
if (!argv.length || argv[0] === "serve" || argv[0] === "stdio") serve();
else if (["-h", "--help", "help"].includes(argv[0])) help();
else if (["-V", "--version"].includes(argv[0])) console.log(VERSION);
else cli(argv).catch((e) => { console.error(e.message); process.exit(1); });
