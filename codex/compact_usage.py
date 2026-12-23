"""A Codex statusline provider using newline-delimited MCP over stdio."""

import json
import sys


URI = "ui://compact-usage/footer"
TOOL = {
    "name": "usage_footer",
    "title": "Compact usage",
    "description": "Show the remaining usage and reset countdown in the Codex footer.",
    "inputSchema": {"type": "object", "properties": {}},
    "_meta": {
        "openai/ui": {"entrypoints": [{"type": "statusline", "resourceUri": URI}]}
    },
}


import math
import time

def render(state):
    limits = (state.get("account") or {}).get("rate_limits") or []
    item = next((x for x in limits if x.get("limit_id") == "codex"), None)
    if item is None:
        item = next((x for x in limits if (x.get("primary_limit") or {}).get("window_minutes") == 300), {})
    windows = [item.get(k) or {} for k in ("primary_limit", "secondary_limit")]
    short, week = [next((w for w in windows if w.get("window_minutes") == n), {}) for n in (300, 10080)]
    def remaining(w):
        used = w.get("used_percent")
        return f"{max(0, 100-used):.0f}%" if used is not None else "--"
    reset = "--"
    if short.get("resets_at"):
        minutes = max(0, math.ceil((short["resets_at"] - time.time()) / 60))
        reset = f"{minutes//60}h {minutes%60:02d}m"
    line = f"5h  {remaining(short)} │ Reset {reset} │ Weekly {remaining(week)}"
    return {"type":"text", "children":[line]}


def respond(method, params):
    if method == "initialize":
        return {
            "protocolVersion": "2025-06-18",
            "capabilities": {"tools": {}, "resources": {}},
            "serverInfo": {"name": "compact-usage", "version": "1.0"},
        }
    if method == "ping":
        return {}
    if method == "tools/list":
        return {"tools": [TOOL]}
    if method == "tools/call":
        if params.get("name") != TOOL["name"]:
            raise ValueError("Unknown tool name")
        return {
            "content": [{"type": "text", "text": f"The statusline resource is {URI}."}]
        }
    if method == "resources/list":
        return {
            "resources": [
                {"name": "footer", "uri": URI, "mimeType": "application/json"}
            ]
        }
    if method == "resources/templates/list":
        return {"resourceTemplates": []}
    if method == "resources/read":
        if params.get("uri") != URI:
            raise ValueError("Unknown resource URI")
        state = params.get("_meta", {}).get("com.openai/codex-statusline-state", {})
        return {
            "contents": [
                {
                    "uri": URI,
                    "mimeType": "application/json",
                    "text": json.dumps(render(state), ensure_ascii=False),
                }
            ]
        }
    raise KeyError(method)


def main():
    for line in sys.stdin.buffer:
        reply = {"jsonrpc": "2.0", "id": None}
        try:
            request = json.loads(line)
            if not isinstance(request, dict) or not isinstance(
                request.get("method"), str
            ):
                reply["error"] = {"code": -32600, "message": "Invalid request"}
            elif "id" not in request:
                continue
            else:
                reply["id"] = request["id"]
                reply["result"] = respond(request["method"], request.get("params", {}))
        except json.JSONDecodeError:
            reply["error"] = {"code": -32700, "message": "Parse error"}
        except KeyError:
            reply["error"] = {"code": -32601, "message": "Method not found"}
        except (TypeError, ValueError, AttributeError):
            reply["error"] = {"code": -32602, "message": "Invalid parameters"}
        print(json.dumps(reply), flush=True)


if __name__ == "__main__":
    main()
