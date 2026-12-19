"""The hirist MCP calls this build needs, and the shape it expects back.

Tool names and the endpoint came from the public README of another techground
build (github.com/Lokendra-egov/fairshot, read 19 December 2026): get_job,
get_company, match_candidates_to_job with only_applicants, skill_market_insights.
They were not exercised against the live server from here, because the key is
handed out at the venue door.

What was verified: the server is reachable, it speaks JSON-RPC, and it answers a
keyless request with {"code":-32001,"message":"Missing or invalid API key"}. The
live panel in docs/index.html makes that call for real.
"""

import json
import os
import urllib.error
import urllib.request

DEFAULT_URL = "https://www.hirist.com/hiristTechground/mcp"
PROTOCOL_VERSION = "2025-06-18"


class MCPError(RuntimeError):
    pass


class Client:
    def __init__(self, url=None, token=None, timeout=45, transport=None):
        self.url = url or os.environ.get("HIRIST_MCP_URL") or DEFAULT_URL
        self.token = token or os.environ.get("HIRIST_MCP_TOKEN")
        self.timeout = timeout
        self.session = None
        self._id = 0
        self._transport = transport

    def _post(self, payload):
        body = json.dumps(payload).encode()
        headers = {"Content-Type": "application/json",
                   "Accept": "application/json, text/event-stream",
                   "MCP-Protocol-Version": PROTOCOL_VERSION}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        if self.session:
            headers["Mcp-Session-Id"] = self.session
        req = urllib.request.Request(self.url, data=body, headers=headers, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                self.session = resp.headers.get("Mcp-Session-Id") or self.session
                raw = resp.read().decode("utf-8", "replace")
                ctype = resp.headers.get("Content-Type", "")
        except urllib.error.HTTPError as exc:
            detail = exc.read().decode("utf-8", "replace")[:400]
            raise MCPError(f"HTTP {exc.code} from the MCP: {detail}") from exc
        except Exception as exc:
            raise MCPError(f"MCP unreachable: {exc}") from exc
        return decode(raw, ctype)

    def rpc(self, method, params=None, notification=False):
        if self._transport:
            return self._transport({"method": method, "params": params})
        payload = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            payload["params"] = params
        if not notification:
            self._id += 1
            payload["id"] = self._id
        result = self._post(payload)
        if notification:
            return None
        if "error" in result:
            raise MCPError(json.dumps(result["error"]))
        return result.get("result", result)

    def initialize(self):
        self.rpc("initialize", {"protocolVersion": PROTOCOL_VERSION, "capabilities": {},
                                "clientInfo": {"name": "replyodds", "version": "0.1.0"}})
        self.rpc("notifications/initialized", {}, notification=True)

    def call(self, tool, arguments=None):
        result = self.rpc("tools/call", {"name": tool, "arguments": arguments or {}})
        return unwrap(result)


def decode(raw, ctype=""):
    raw = (raw or "").strip()
    if not raw:
        return {}
    if "text/event-stream" in ctype or raw.startswith(("event:", "data:")):
        for line in raw.splitlines():
            if line.startswith("data:"):
                chunk = line[5:].strip()
                if chunk and chunk != "[DONE]":
                    return json.loads(chunk)
        raise MCPError("event stream contained no data line")
    return json.loads(raw)


def unwrap(result):
    if not isinstance(result, dict):
        return result
    if "structuredContent" in result:
        return result["structuredContent"]
    for block in result.get("content") or []:
        if block.get("type") == "text":
            try:
                return json.loads(block["text"])
            except ValueError:
                return block["text"]
    return result
