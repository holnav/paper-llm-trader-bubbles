"""One isolated trader call through the Claude Code CLI (subscription auth).

Every call:
  - is a brand-new CLI session (no --resume, --no-session-persistence),
  - runs in an empty, neutrally named folder outside the project (~/sbx/a),
  - has a scrubbed environment (env -i style) plus switches that turn off
    CLAUDE.md, memory, attachments, advisor tool, skills, telemetry,
  - has no built-in tools and no MCP servers,
  - replaces Claude Code's default system prompt with our own,
  - goes through a local capture proxy that logs the exact wire request/response.

Each call (including failures and retries) is appended to a JSONL log; nothing is overwritten.
"""
import datetime as dt
import json
import os
import subprocess
import time
import uuid

CLI_VERSION = "2.1.345"
CLI = os.path.expanduser(f"~/.local/share/claude/versions/{CLI_VERSION}")
SANDBOX = os.path.expanduser("~/sbx/a")
MODEL = "claude-sonnet-5-5"
EFFORT = "medium"

ISOLATION_ENV = {
    "DISABLE_AUTOUPDATER": "1",
    "CLAUDE_CODE_DISABLE_ADVISOR_TOOL": "1",
    "CLAUDE_CODE_DISABLE_ATTACHMENTS": "1",
    "CLAUDE_CODE_DISABLE_CLAUDE_MDS": "1",
    "CLAUDE_CODE_DISABLE_AUTO_MEMORY": "1",
    "CLAUDE_CODE_DISABLE_ORG_MEMORY": "1",
    "CLAUDE_CODE_DISABLE_GIT_INSTRUCTIONS": "1",
    "CLAUDE_CODE_DISABLE_BUNDLED_SKILLS": "1",
    "CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC": "1",
}

ISOLATION_FLAGS = [
    "--tools", "",
    "--strict-mcp-config",
    "--setting-sources", "",
    "--disable-slash-commands",
    "--safe-mode",
    "--no-session-persistence",
]


def now_iso():
    return dt.datetime.now(dt.timezone.utc).astimezone().isoformat(timespec="milliseconds")


def build_env(proxy_port, extra_env=None):
    env = {
        "HOME": os.environ["HOME"],
        "USER": os.environ.get("USER", ""),
        "PATH": "/usr/bin:/bin:/usr/sbin:/sbin",
        "LANG": "en_US.UTF-8",
    }
    env.update(ISOLATION_ENV)
    if proxy_port:
        env["ANTHROPIC_BASE_URL"] = f"http://127.0.0.1:{proxy_port}"
    if extra_env:
        env.update(extra_env)
    return env


def build_argv(system_prompt, user_prompt, model=MODEL, effort=EFFORT, isolation_flags=None, extra_args=None):
    flags = ISOLATION_FLAGS if isolation_flags is None else isolation_flags
    argv = [CLI, "-p", user_prompt, "--model", model, "--effort", effort, *flags,
            "--system-prompt", system_prompt, "--output-format", "stream-json", "--verbose"]
    if extra_args:
        argv += extra_args
    return argv


def parse_stream(stdout):
    out = {"init_model": None, "response_models": [], "result_text": None, "is_error": None,
           "session_id": None, "model_usage": None, "api_error": None, "text_blocks": [],
           "tool_uses": [], "thinking_blocks": 0}
    for line in stdout.splitlines():
        try:
            d = json.loads(line)
        except Exception:
            continue
        t = d.get("type")
        if t == "system" and d.get("subtype") == "init":
            out["init_model"] = d.get("model")
            out["session_id"] = d.get("session_id")
            out["init_tools"] = d.get("tools")
            out["init_mcp_servers"] = d.get("mcp_servers")
        elif t == "assistant":
            m = d.get("message", {})
            out["response_models"].append(m.get("model"))
            for c in m.get("content", []):
                if c.get("type") == "text":
                    out["text_blocks"].append(c.get("text"))
                elif c.get("type") in ("tool_use", "server_tool_use"):
                    out["tool_uses"].append(c)
                elif c.get("type") in ("thinking", "redacted_thinking"):
                    out["thinking_blocks"] += 1
        elif t == "result":
            out["result_text"] = d.get("result")
            out["is_error"] = d.get("is_error")
            out["model_usage"] = d.get("modelUsage")
            out["api_error"] = d.get("api_error")
            out["session_id"] = out["session_id"] or d.get("session_id")
    return out


def call(system_prompt, user_prompt, log_path, proxy_port, meta=None, timeout=600,
         extra_env=None, isolation_flags=None, extra_args=None, cwd=SANDBOX, attempt=1):
    """Run one trader call and append the full raw record to log_path. Returns the record."""
    call_id = str(uuid.uuid4())
    env = build_env(proxy_port, extra_env)
    argv = build_argv(system_prompt, user_prompt, isolation_flags=isolation_flags, extra_args=extra_args)
    t0 = now_iso()
    m0 = time.time()
    try:
        p = subprocess.run(argv, cwd=cwd, env=env, stdin=subprocess.DEVNULL,
                           capture_output=True, text=True, timeout=timeout)
        stdout, stderr, rc, timed_out = p.stdout, p.stderr, p.returncode, False
    except subprocess.TimeoutExpired as e:
        stdout = (e.stdout or b"").decode("utf-8", "replace") if isinstance(e.stdout, bytes) else (e.stdout or "")
        stderr = (e.stderr or b"").decode("utf-8", "replace") if isinstance(e.stderr, bytes) else (e.stderr or "")
        rc, timed_out = None, True
    parsed = parse_stream(stdout)
    wire = None
    sid = parsed.get("session_id")
    if proxy_port and sid:
        import capture_proxy
        for _ in range(50):  # proxy appends after the stream ends; wait up to 5 s
            if sid in capture_proxy.SESSIONS:
                break
            time.sleep(0.1)
        wire = capture_proxy.SESSIONS.get(sid)
    rec = {
        "call_id": call_id,
        "attempt": attempt,
        "t_start": t0,
        "t_end": now_iso(),
        "duration_s": round(time.time() - m0, 3),
        "meta": meta or {},
        "cli_path": CLI,
        "cli_version": CLI_VERSION,
        "requested_model": MODEL,
        "requested_effort": EFFORT,
        "cwd": cwd,
        "argv": argv,
        "env": {k: v for k, v in env.items() if k not in ("HOME", "USER")},
        "system_prompt": system_prompt,
        "user_prompt": user_prompt,
        "returncode": rc,
        "timed_out": timed_out,
        "stdout_raw": stdout,
        "stderr_raw": stderr,
        "parsed": parsed,
        "wire": wire,
    }
    with open(log_path, "a", encoding="utf-8") as f:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    return rec
