"""Local logging proxy for trader calls.

Forwards requests from the Claude CLI to https://api.anthropic.com unchanged and
appends the exact request body (JSON as sent: system prompt, messages, tools,
thinking/effort params, model) and the raw response body to a JSONL file.

Authorization / cookie / api-key headers are NEVER written to disk.
Only header *names* (not values) of sensitive headers are recorded.

Usage: python3 capture_proxy.py <port> <log.jsonl>
"""
import http.client
import http.server
import json
import ssl
import sys
import threading
import time
import uuid

UPSTREAM = "api.anthropic.com"
SENSITIVE = {"authorization", "x-api-key", "cookie", "set-cookie", "proxy-authorization"}
LOCK = threading.Lock()
SESSIONS = {}  # session_id -> list of wire summaries (filled after each request completes)


def _summary(req_json, resp_text, status):
    resp_model = None
    for line in resp_text.splitlines():
        if line.startswith("data:") and '"message_start"' in line:
            try:
                resp_model = json.loads(line[5:])["message"]["model"]
            except Exception:
                pass
            break
    b = req_json if isinstance(req_json, dict) else {}
    sid = None
    try:
        sid = json.loads((b.get("metadata") or {}).get("user_id", "{}")).get("session_id")
    except Exception:
        pass
    return sid, {"status": status, "request_model": b.get("model"), "output_config": b.get("output_config"),
                 "thinking": b.get("thinking"), "tools": [t.get("name", t.get("type")) for t in b.get("tools", []) or []],
                 "response_model": resp_model}


def safe_headers(items):
    out = {}
    for k, v in items:
        out[k] = "<redacted>" if k.lower() in SENSITIVE else v
    return out


class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, *a):  # silence default stderr logging
        pass

    def _forward(self):
        rid = str(uuid.uuid4())
        n = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(n) if n else b""
        t0 = time.time()
        conn = http.client.HTTPSConnection(UPSTREAM, context=ssl.create_default_context(), timeout=600)
        fwd = {k: v for k, v in self.headers.items() if k.lower() not in ("host", "accept-encoding", "connection")}
        fwd["Host"] = UPSTREAM
        fwd["Accept-Encoding"] = "identity"
        conn.request(self.command, self.path, body=body, headers=fwd)
        resp = conn.getresponse()
        self.send_response(resp.status)
        for k, v in resp.getheaders():
            if k.lower() in ("transfer-encoding", "connection", "content-length", "content-encoding"):
                continue
            self.send_header(k, v)
        self.send_header("Transfer-Encoding", "chunked")
        self.send_header("Connection", "close")
        self.end_headers()
        chunks = []
        while True:
            c = resp.read1(65536) if hasattr(resp, "read1") else resp.read(65536)
            if not c:
                break
            chunks.append(c)
            self.wfile.write(b"%x\r\n%s\r\n" % (len(c), c))
            self.wfile.flush()
        self.wfile.write(b"0\r\n\r\n")
        self.wfile.flush()
        conn.close()
        try:
            req_json = json.loads(body) if body else None
        except Exception:
            req_json = {"_unparsed": body.decode("utf-8", "replace")}
        rec = {
            "proxy_record_id": rid,
            "t_request": t0,
            "t_done": time.time(),
            "method": self.command,
            "path": self.path,
            "request_headers": safe_headers(self.headers.items()),
            "request_body": req_json,
            "status": resp.status,
            "response_headers": safe_headers(resp.getheaders()),
            "response_body": b"".join(chunks).decode("utf-8", "replace"),
        }
        sid, summ = _summary(req_json, rec["response_body"], resp.status)
        summ["proxy_record_id"] = rid
        with LOCK:
            with open(LOGFILE, "a", encoding="utf-8") as f:
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            if sid and "/v1/messages" in self.path:
                SESSIONS.setdefault(sid, []).append(summ)

    do_POST = _forward
    do_GET = _forward


LOGFILE = None


def start(port, logfile):
    """Start the proxy in a background thread (port 0 = pick a free port). Returns the bound port."""
    global LOGFILE
    LOGFILE = logfile
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv.server_address[1]


if __name__ == "__main__":
    port = int(sys.argv[1])
    LOGFILE = sys.argv[2]
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", port), Handler)
    print(f"proxy listening on 127.0.0.1:{port} -> {UPSTREAM}, log={LOGFILE}", flush=True)
    srv.serve_forever()
