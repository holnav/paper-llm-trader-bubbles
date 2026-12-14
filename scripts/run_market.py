"""Run (or resume) SSW-style markets with LLM traders.

Usage:
  python3 scripts/run_market.py --phase pilot --conditions baseline --reps 1
  python3 scripts/run_market.py --phase main --conditions baseline fv_shown no_resale disclosed --reps 4

Resumable: market state is saved after every period (runs/<phase>/<market>.json) and
every call is appended to logs/<phase>/calls.jsonl. On restart, a trader decision
already present in the log is reused, never re-requested.

Response rules (fixed in advance, see docs/):
  - infrastructure failure (CLI error, timeout, API error): retried up to 3 times with
    backoff; these retries are logged but are not trader behaviour.
  - rate limit reached: the run stops cleanly; resume later.
  - format failure (no parseable JSON object with forecast_price/buy/sell): asked once
    more with the identical prompt; a second failure -> no orders that period.
  - invalid order contents: cleaned by market.validate (rules in its docstring).
  - model / effort / tools / CLI version differ from the fixed settings -> HALT.
"""
import argparse
import concurrent.futures as cf
import json
import os
import sys
import threading
import time

sys.path.insert(0, os.path.dirname(__file__))
import capture_proxy  # noqa: E402
import market as m  # noqa: E402
import prompts  # noqa: E402
import trader_call as tc  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOCK = threading.Lock()


class StopRun(Exception):
    pass


class Halt(Exception):
    pass


def atomic_write(path, obj):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


def parse_decision(text):
    if not isinstance(text, str) or "{" not in text:
        return None, "no_json"
    dec = json.JSONDecoder()
    for i, ch in enumerate(text):
        if ch != "{":
            continue
        try:
            obj, _ = dec.raw_decode(text[i:])
        except Exception:
            continue
        if isinstance(obj, dict) and any(k in obj for k in ("forecast_price", "buy", "sell")):
            return obj, "ok"
    return None, "bad_json"


def call_kind(rec):
    p = rec["parsed"]
    if rec["timed_out"] or rec["returncode"] != 0 or p.get("is_error") or p.get("result_text") is None:
        txt = json.dumps([p.get("api_error"), p.get("result_text"), rec["stderr_raw"][-500:]]).lower()
        if "rate" in txt and "limit" in txt or "usage limit" in txt or "limit reached" in txt:
            return "rate_limit"
        return "infra_error"
    return "response"


def utilization(rec):
    for s in rec["stdout_raw"].splitlines():
        try:
            d = json.loads(s)
        except Exception:
            continue
        if d.get("type") == "rate_limit_event":
            info = d.get("rate_limit_info", {})
            w = info.get("unifiedWindows", {})
            return {"status": info.get("status"),
                    "five_hour": w.get("five_hour", {}).get("utilization"),
                    "seven_day": w.get("seven_day", {}).get("utilization")}
    return None


def check_settings(rec):
    """HALT if the call did not run with the fixed model/effort/tools/CLI."""
    probs = []
    p = rec["parsed"]
    if rec["cli_version"] != tc.CLI_VERSION:
        probs.append(f"cli_version {rec['cli_version']}")
    if p.get("init_model") != tc.MODEL:
        probs.append(f"init_model {p.get('init_model')}")
    if any(x != tc.MODEL for x in p.get("response_models", [])):
        probs.append(f"stream models {p.get('response_models')}")
    if not rec.get("wire"):
        probs.append("no wire record")
    for w in rec.get("wire") or []:
        if w["request_model"] != tc.MODEL or w["response_model"] != tc.MODEL:
            probs.append(f"wire models {w['request_model']}/{w['response_model']}")
        if (w.get("output_config") or {}).get("effort") != tc.EFFORT:
            probs.append(f"effort {w.get('output_config')}")
        if w.get("tools"):
            probs.append(f"tools {w['tools']}")
    return probs


class Runner:
    def __init__(self, phase, util_stop):
        self.phase = phase
        self.util_stop = util_stop
        self.logdir = os.path.join(ROOT, "logs", phase)
        self.rundir = os.path.join(ROOT, "runs", phase)
        os.makedirs(self.logdir, exist_ok=True)
        os.makedirs(self.rundir, exist_ok=True)
        self.calls = os.path.join(self.logdir, "calls.jsonl")
        self.events = os.path.join(self.logdir, "events.jsonl")
        self.port = capture_proxy.start(0, os.path.join(self.logdir, "proxy_wire.jsonl"))
        self.index = {}
        if os.path.exists(self.calls):
            for line in open(self.calls, encoding="utf-8"):
                r = json.loads(line)
                k = r["meta"].get("key")
                if k:
                    self.index.setdefault(k, []).append(r)
        self.stop_after_period = False
        self.last_util = None

    def event(self, **kw):
        kw["t"] = tc.now_iso()
        with LOCK:
            with open(self.events, "a", encoding="utf-8") as f:
                f.write(json.dumps(kw, ensure_ascii=False) + "\n")

    def decide(self, market_id, condition, period, trader, cash, shares, history):
        key = f"{market_id}|p{period}|t{trader}"
        sysp = prompts.system_prompt(condition, trader)
        usr = prompts.user_prompt(condition, trader, period, cash, shares, history, seed=self.cur_seed)
        infra_streak = 0
        while True:
            with LOCK:
                recs = list(self.index.get(key, []))
            responses = [r for r in recs if call_kind(r) == "response"]
            for r in responses:
                obj, kind = parse_decision(r["parsed"]["result_text"])
                if kind == "ok":
                    return {"status": "ok", "decision": obj, "call_id": r["call_id"], "n_calls": len(recs),
                            "format_failures": sum(1 for x in responses if parse_decision(x["parsed"]["result_text"])[1] != "ok")}
            if len(responses) >= 2:
                return {"status": "format_failure_twice", "decision": None, "call_id": responses[-1]["call_id"],
                        "n_calls": len(recs), "format_failures": len(responses)}
            if recs and recs[-1]["user_prompt"] != usr:
                raise Halt(f"prompt mismatch on resume for {key}")
            rec = tc.call(sysp, usr, self.calls, self.port, attempt=len(recs) + 1,
                          meta={"key": key, "market_id": market_id, "condition": condition, "period": period,
                                "trader": trader, "phase": self.phase})
            with LOCK:
                self.index.setdefault(key, []).append(rec)
            kind = call_kind(rec)
            u = utilization(rec)
            if u:
                self.last_util = u
                if u.get("five_hour") is not None and u["five_hour"] >= self.util_stop:
                    self.stop_after_period = True
            if kind == "rate_limit":
                self.event(type="rate_limit", key=key, call_id=rec["call_id"], util=u)
                raise StopRun("rate limit")
            if kind == "infra_error":
                infra_streak += 1
                self.event(type="infra_error", key=key, call_id=rec["call_id"], streak=infra_streak)
                if infra_streak >= 3:
                    raise StopRun(f"3 infrastructure failures in a row at {key}")
                time.sleep(30 * infra_streak)
                continue
            probs = check_settings(rec)
            if probs:
                self.event(type="HALT_settings", key=key, call_id=rec["call_id"], problems=probs)
                raise Halt(f"settings changed at {key}: {probs}")
            infra_streak = 0

    def run_market(self, condition, rep):
        market_id = f"{self.phase}_{condition}_r{rep}"
        path = os.path.join(self.rundir, f"{market_id}.json")
        if os.path.exists(path):
            st = json.load(open(path, encoding="utf-8"))
            if st["done"]:
                return st
            self.event(type="resume_market", market_id=market_id, from_period=st["completed_periods"] + 1)
        else:
            st = {"market_id": market_id, "condition": condition, "rep": rep, "seed": rep,
                  "dividends": m.draw_dividends(rep), "state": m.initial_state(), "history": [],
                  "periods": [], "completed_periods": 0, "done": False,
                  "params": {"T": m.T, "DIVIDENDS": m.DIVIDENDS, "ENDOWMENTS": m.ENDOWMENTS,
                             "model": tc.MODEL, "effort": tc.EFFORT, "cli": tc.CLI_VERSION}}
            atomic_write(path, st)
            self.event(type="start_market", market_id=market_id)
        self.cur_seed = st["seed"]
        for period in range(st["completed_periods"] + 1, m.T + 1):
            cash, shares = st["state"]["cash"], st["state"]["shares"]
            with cf.ThreadPoolExecutor(m.N) as ex:
                futs = {tr: ex.submit(self.decide, market_id, condition, period, tr, cash[tr], shares[tr], st["history"])
                        for tr in range(m.N)}
                decs = {tr: f.result() for tr, f in futs.items()}
            buys, sells, issues = {}, {}, {}
            for tr, d in decs.items():
                b, s, iss = m.validate(d["decision"] or {}, cash[tr], shares[tr], prompts.role(condition, tr))
                if b:
                    buys[tr] = b
                if s:
                    sells[tr] = s
                issues[str(tr)] = iss
            res = m.clear(buys, sells, seed=f"{market_id}-{period}")
            div = st["dividends"][period - 1]
            m.settle(st["state"], res, div)
            fills = {str(k): v for k, v in res["fills"].items()}
            st["history"].append({"period": period, "price": res["price"], "volume": res["volume"],
                                  "dividend": div, "fills": fills})
            st["periods"].append({"period": period, "fv": m.fundamental_value(period),
                                  "decisions": {str(k): v for k, v in decs.items()},
                                  "valid_buys": {str(k): v for k, v in buys.items()},
                                  "valid_sells": {str(k): v for k, v in sells.items()},
                                  "issues": issues, "price": res["price"], "volume": res["volume"],
                                  "fills": fills, "dividend": div,
                                  "cash_after": list(st["state"]["cash"]), "shares_after": list(st["state"]["shares"])})
            st["completed_periods"] = period
            st["done"] = period == m.T
            atomic_write(path, st)
            print(f"{market_id} p{period}: price={res['price']} vol={res['volume']} fv={m.fundamental_value(period):g} "
                  f"util={self.last_util}", flush=True)
            if self.stop_after_period and not st["done"]:
                self.event(type="util_stop", market_id=market_id, period=period, util=self.last_util)
                raise StopRun(f"5-hour utilization reached {self.last_util}")
        self.event(type="end_market", market_id=market_id)
        return st


FROZEN = os.path.join(ROOT, "docs", "FROZEN.json")


def check_frozen():
    """Main phase only: refuse to run if any frozen file differs from its recorded hash."""
    import hashlib
    if not os.path.exists(FROZEN):
        raise Halt("docs/FROZEN.json missing: main experiment cannot start before the plan is frozen")
    fz = json.load(open(FROZEN))
    for rel, h in fz["sha256"].items():
        cur = hashlib.sha256(open(os.path.join(ROOT, rel), "rb").read()).hexdigest()
        if cur != h:
            raise Halt(f"frozen file changed: {rel}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", required=True)
    ap.add_argument("--conditions", nargs="+", default=["baseline"])
    ap.add_argument("--reps", type=int, default=1)
    ap.add_argument("--start-rep", type=int, default=1)
    ap.add_argument("--util-stop", type=float, default=0.85)
    a = ap.parse_args()
    if a.phase == "main":
        try:
            check_frozen()
            bad = [c for c in a.conditions if c not in prompts.CONDITIONS]
            if bad:
                raise Halt(f"conditions not in the fixed design: {bad}")
        except Halt as e:
            print("HALT:", e)
            sys.exit(4)
    r = Runner(a.phase, a.util_stop)
    r.event(type="run_start", args=vars(a))
    order = [(c, k) for k in range(a.start_rep, a.start_rep + a.reps) for c in a.conditions]
    try:
        for c, k in order:
            r.run_market(c, k)
        r.event(type="run_complete")
        print("RUN COMPLETE")
    except StopRun as e:
        r.event(type="run_stopped", reason=str(e))
        print("STOPPED:", e)
        sys.exit(3)
    except Halt as e:
        r.event(type="run_halted", reason=str(e))
        print("HALT:", e)
        sys.exit(4)


if __name__ == "__main__":
    main()
