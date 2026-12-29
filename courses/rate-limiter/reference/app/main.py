"""Reference implementation for Build your own Rate Limiter (stdlib only)."""

from __future__ import annotations

import argparse
from collections import deque
from dataclasses import dataclass
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import math
import signal
import sys
import threading
import time
from typing import Any
from urllib.parse import urlsplit

EPS = 1e-9


@dataclass(frozen=True)
class Decision:
    allowed: bool
    remaining: int
    retry_after: float


@dataclass(frozen=True)
class CostRules:
    default_cost: float
    paths: dict[str, float]

    @classmethod
    def from_file(cls, path: str) -> "CostRules":
        with open(path, "r", encoding="utf-8") as fh:
            raw = json.load(fh)
        if not isinstance(raw, dict):
            raise ValueError("Rules file must contain a JSON object.")
        default_cost = float(raw.get("default_cost", 1.0))
        if default_cost < 0:
            raise ValueError("default_cost must be non-negative.")
        raw_paths = raw.get("paths", {})
        if not isinstance(raw_paths, dict):
            raise ValueError("'paths' in rules file must be a JSON object.")
        paths: dict[str, float] = {}
        for k, v in raw_paths.items():
            cost = float(v)
            if cost < 0:
                raise ValueError(f"Cost for path {k!r} must be non-negative.")
            paths[str(k)] = cost
        return cls(default_cost=default_cost, paths=paths)

    def cost_for(self, path: str) -> float:
        if path in self.paths:
            return self.paths[path]
        best_prefix = ""
        best_cost: float | None = None
        for prefix, cost in self.paths.items():
            if not prefix or prefix == "/":
                continue
            norm = prefix.rstrip("/")
            if path.startswith(norm + "/") or (prefix.endswith("/") and path.startswith(prefix)):
                if len(prefix) > len(best_prefix):
                    best_prefix = prefix
                    best_cost = cost
        return self.default_cost if best_cost is None else best_cost


class BaseLimiter:
    """Shared per-key TTL eviction, stats counters, and lock synchronization."""

    def __init__(self, limit_value: float, ttl: float | None = None) -> None:
        self.limit_value = limit_value
        self.ttl = ttl
        self._lock = threading.Lock()
        self._last_seen: dict[str, float] = {}
        self.evicted_keys = 0
        self.allowed_count = 0
        self.denied_count = 0

    def _delete_state(self, key: str) -> None:
        raise NotImplementedError

    def _check_key(self, key: str, now: float, cost: float) -> Decision:
        raise NotImplementedError

    def _evict_expired(self, now: float) -> None:
        if self.ttl is None:
            return
        expired = [k for k, ts in self._last_seen.items() if now - ts > self.ttl + EPS]
        for k in expired:
            del self._last_seen[k]
            self._delete_state(k)
            self.evicted_keys += 1

    def check(self, key: str, now: float, cost: float = 1.0) -> Decision:
        if cost < 0:
            raise ValueError(f"Request cost must be non-negative, got {cost}.")
        with self._lock:
            self._evict_expired(now)
            decision = self._check_key(key, now, cost)
            self._last_seen[key] = now
            if decision.allowed:
                self.allowed_count += 1
            else:
                self.denied_count += 1
            return decision

    def stats(self) -> dict[str, int]:
        with self._lock:
            return {
                "active_keys": len(self._last_seen),
                "evicted_keys": self.evicted_keys,
                "allowed": self.allowed_count,
                "denied": self.denied_count,
            }


class FixedWindowLimiter(BaseLimiter):
    def __init__(self, limit: int, window: float, ttl: float | None = None) -> None:
        if limit < 0 or window <= 0:
            raise ValueError("limit must be >= 0 and window must be > 0.")
        super().__init__(limit_value=float(limit), ttl=ttl)
        self.limit = float(limit)
        self.window = float(window)
        self._state: dict[str, tuple[int, float]] = {}

    def _delete_state(self, key: str) -> None:
        self._state.pop(key, None)

    def _check_key(self, key: str, now: float, cost: float) -> Decision:
        win_id = math.floor(now / self.window)
        stored = self._state.get(key)
        if stored is None or stored[0] != win_id:
            count = 0.0
        else:
            count = stored[1]

        if cost <= 0:
            self._state[key] = (win_id, count)
            rem = max(0, int(math.floor(self.limit - count + EPS)))
            return Decision(True, rem, 0.0)

        if count + cost <= self.limit + EPS:
            count += cost
            self._state[key] = (win_id, count)
            rem = max(0, int(math.floor(self.limit - count + EPS)))
            return Decision(True, rem, 0.0)

        self._state[key] = (win_id, count)
        retry_after = max(0.0, (win_id + 1) * self.window - now)
        return Decision(False, 0, retry_after)


class SlidingWindowLogLimiter(BaseLimiter):
    def __init__(self, limit: int, window: float, ttl: float | None = None) -> None:
        if limit < 0 or window <= 0:
            raise ValueError("limit must be >= 0 and window must be > 0.")
        super().__init__(limit_value=float(limit), ttl=ttl)
        self.limit = float(limit)
        self.window = float(window)
        self._logs: dict[str, deque[tuple[float, float]]] = {}

    def _delete_state(self, key: str) -> None:
        self._logs.pop(key, None)

    def _check_key(self, key: str, now: float, cost: float) -> Decision:
        dq = self._logs.get(key)
        if dq is None:
            dq = deque()
            self._logs[key] = dq

        while dq and now - dq[0][0] >= self.window - EPS:
            dq.popleft()

        used = sum(entry_cost for _, entry_cost in dq)

        if cost <= 0:
            rem = max(0, int(math.floor(self.limit - used + EPS)))
            return Decision(True, rem, 0.0)

        if used + cost <= self.limit + EPS:
            dq.append((now, cost))
            used += cost
            rem = max(0, int(math.floor(self.limit - used + EPS)))
            return Decision(True, rem, 0.0)

        need_to_free = (used + cost) - self.limit
        freed = 0.0
        retry_ts = dq[0][0] if dq else now
        for ts_entry, entry_cost in dq:
            freed += entry_cost
            retry_ts = ts_entry
            if freed + EPS >= need_to_free:
                break
        retry_after = max(0.0, (retry_ts + self.window) - now)
        return Decision(False, 0, retry_after)


class SlidingWindowCounterLimiter(BaseLimiter):
    def __init__(self, limit: int, window: float, ttl: float | None = None) -> None:
        if limit < 0 or window <= 0:
            raise ValueError("limit must be >= 0 and window must be > 0.")
        super().__init__(limit_value=float(limit), ttl=ttl)
        self.limit = float(limit)
        self.window = float(window)
        # key -> (curr_id, curr_count, prev_id, prev_count)
        self._state: dict[str, tuple[int, float, int, float]] = {}

    def _delete_state(self, key: str) -> None:
        self._state.pop(key, None)

    def _check_key(self, key: str, now: float, cost: float) -> Decision:
        win_id = math.floor(now / self.window)
        stored = self._state.get(key)
        if stored is None:
            curr_id, curr_count, prev_id, prev_count = win_id, 0.0, win_id - 1, 0.0
        else:
            curr_id, curr_count, prev_id, prev_count = stored
            if win_id == curr_id + 1:
                prev_id, prev_count = curr_id, curr_count
                curr_id, curr_count = win_id, 0.0
            elif win_id > curr_id + 1:
                prev_id, prev_count = win_id - 1, 0.0
                curr_id, curr_count = win_id, 0.0

        elapsed = max(0.0, now - win_id * self.window)
        weight = max(0.0, 1.0 - elapsed / self.window)
        effective_prev = prev_count if prev_id == win_id - 1 else 0.0
        estimated = effective_prev * weight + curr_count

        if cost <= 0:
            self._state[key] = (curr_id, curr_count, prev_id, prev_count)
            rem = max(0, int(math.floor(self.limit - estimated + EPS)))
            return Decision(True, rem, 0.0)

        if estimated + cost <= self.limit + EPS:
            curr_count += cost
            self._state[key] = (curr_id, curr_count, prev_id, prev_count)
            rem = max(0, int(math.floor(self.limit - (estimated + cost) + EPS)))
            return Decision(True, rem, 0.0)

        self._state[key] = (curr_id, curr_count, prev_id, prev_count)
        time_to_boundary = max(0.0, self.window - elapsed)
        if effective_prev > EPS:
            target_prev = self.limit - curr_count - cost
            if target_prev >= -EPS:
                target_prev = max(0.0, target_prev)
                dt = self.window * (1.0 - target_prev / effective_prev) - elapsed
                retry_after = max(0.0, min(dt, time_to_boundary))
            else:
                retry_after = time_to_boundary
        else:
            retry_after = time_to_boundary
        return Decision(False, 0, retry_after)


class TokenBucketLimiter(BaseLimiter):
    def __init__(self, capacity: float, refill: float, ttl: float | None = None) -> None:
        if capacity < 0 or refill < 0:
            raise ValueError("capacity and refill must be non-negative.")
        super().__init__(limit_value=float(capacity), ttl=ttl)
        self.capacity = float(capacity)
        self.refill = float(refill)
        self._state: dict[str, tuple[float, float]] = {}

    def _delete_state(self, key: str) -> None:
        self._state.pop(key, None)

    def _check_key(self, key: str, now: float, cost: float) -> Decision:
        stored = self._state.get(key)
        if stored is None:
            tokens, last_ts = self.capacity, now
        else:
            tokens, last_ts = stored
            elapsed = max(0.0, now - last_ts)
            tokens = min(self.capacity, tokens + elapsed * self.refill)
            last_ts = now

        if cost <= 0:
            self._state[key] = (tokens, last_ts)
            rem = max(0, int(math.floor(tokens + EPS)))
            return Decision(True, rem, 0.0)

        if tokens + EPS >= cost:
            tokens = max(0.0, tokens - cost)
            self._state[key] = (tokens, last_ts)
            rem = max(0, int(math.floor(tokens + EPS)))
            return Decision(True, rem, 0.0)

        # Atomic check: do not drain tokens on denial.
        self._state[key] = (tokens, last_ts)
        deficit = max(0.0, cost - tokens)
        retry_after = deficit / self.refill if self.refill > 0 else float("inf")
        return Decision(False, 0, retry_after)


class LeakyBucketLimiter(BaseLimiter):
    def __init__(self, capacity: float, rate: float, ttl: float | None = None) -> None:
        if capacity < 0 or rate < 0:
            raise ValueError("capacity and rate must be non-negative.")
        super().__init__(limit_value=float(capacity), ttl=ttl)
        self.capacity = float(capacity)
        self.rate = float(rate)
        self._state: dict[str, tuple[float, float]] = {}

    def _delete_state(self, key: str) -> None:
        self._state.pop(key, None)

    def _check_key(self, key: str, now: float, cost: float) -> Decision:
        stored = self._state.get(key)
        if stored is None:
            level, last_ts = 0.0, now
        else:
            level, last_ts = stored
            elapsed = max(0.0, now - last_ts)
            level = max(0.0, level - elapsed * self.rate)
            last_ts = now

        if cost <= 0:
            self._state[key] = (level, last_ts)
            rem = max(0, int(math.floor(self.capacity - level + EPS)))
            return Decision(True, rem, 0.0)

        if level + cost <= self.capacity + EPS:
            level += cost
            self._state[key] = (level, last_ts)
            rem = max(0, int(math.floor(self.capacity - level + EPS)))
            return Decision(True, rem, 0.0)

        # Atomic check: do not increase water level on denial.
        self._state[key] = (level, last_ts)
        overflow = max(0.0, level + cost - self.capacity)
        retry_after = overflow / self.rate if self.rate > 0 else float("inf")
        return Decision(False, 0, retry_after)


def build_limiter(args: argparse.Namespace) -> BaseLimiter:
    ttl = args.ttl
    algo = args.algo
    if algo == "fixed-window":
        if args.limit is None or args.window is None:
            raise ValueError("fixed-window requires --limit and --window.")
        return FixedWindowLimiter(args.limit, args.window, ttl=ttl)
    if algo == "sliding-window-log":
        if args.limit is None or args.window is None:
            raise ValueError("sliding-window-log requires --limit and --window.")
        return SlidingWindowLogLimiter(args.limit, args.window, ttl=ttl)
    if algo == "sliding-window-counter":
        if args.limit is None or args.window is None:
            raise ValueError("sliding-window-counter requires --limit and --window.")
        return SlidingWindowCounterLimiter(args.limit, args.window, ttl=ttl)
    if algo == "token-bucket":
        if args.capacity is None or args.refill is None:
            raise ValueError("token-bucket requires --capacity and --refill.")
        return TokenBucketLimiter(args.capacity, args.refill, ttl=ttl)
    if algo == "leaky-bucket":
        if args.capacity is None or args.rate is None:
            raise ValueError("leaky-bucket requires --capacity and --rate.")
        return LeakyBucketLimiter(args.capacity, args.rate, ttl=ttl)
    raise ValueError(f"Unknown algorithm: {algo!r}")


def format_number(val: float) -> int | float:
    if abs(val - round(val)) <= EPS:
        return int(round(val))
    return val


def cmd_sim(args: argparse.Namespace) -> int:
    limiter = build_limiter(args)
    rules = CostRules.from_file(args.rules) if args.rules else None

    for lineno, raw_line in enumerate(sys.stdin, start=1):
        line = raw_line.strip()
        if not line:
            continue
        parts = line.split()
        if len(parts) < 2 or len(parts) > 3:
            print(f"Line {lineno}: expected '<timestamp> <key> [cost_or_path]', got {line!r}", file=sys.stderr)
            return 2
        ts = float(parts[0])
        key = parts[1]
        if len(parts) == 3:
            third = parts[2]
            if rules is not None and third.startswith("/"):
                cost = rules.cost_for(third)
            else:
                cost = float(third)
        else:
            cost = rules.default_cost if rules is not None else 1.0

        decision = limiter.check(key, ts, cost)
        if decision.allowed:
            print(f"ALLOW {decision.remaining}")
        else:
            retry_str = "inf" if math.isinf(decision.retry_after) else f"{max(0.0, decision.retry_after):.2f}"
            print(f"DENY {retry_str}")

    if args.stats:
        print(f"STATS {json.dumps(limiter.stats())}")
    return 0


class RateLimitHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True

    def __init__(self, server_address: tuple[str, int], limiter: BaseLimiter, rules: CostRules | None) -> None:
        self.limiter = limiter
        self.rules = rules
        super().__init__(server_address, RateLimitHandler)


class RateLimitHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
        return

    def _send_json(self, status: int, payload: dict[str, Any], extra_headers: dict[str, str]) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Connection", "close")
        for header_name, header_val in extra_headers.items():
            self.send_header(header_name, header_val)
        self.end_headers()
        self.wfile.write(body)

    def _handle(self) -> None:
        srv: RateLimitHTTPServer = self.server  # type: ignore[assignment]
        api_key = self.headers.get("X-API-Key", "").strip()
        key = api_key if api_key else self.client_address[0]
        path = urlsplit(self.path).path or "/"
        cost = srv.rules.cost_for(path) if srv.rules is not None else 1.0
        now = time.monotonic()

        decision = srv.limiter.check(key, now, cost)
        limit_header = str(int(round(srv.limiter.limit_value)))

        if decision.allowed:
            headers = {
                "X-RateLimit-Limit": limit_header,
                "X-RateLimit-Remaining": str(decision.remaining),
            }
            payload = {
                "ok": True,
                "path": path,
                "key": key,
                "cost": format_number(cost),
            }
            self._send_json(200, payload, headers)
        else:
            retry_int = 1 if math.isinf(decision.retry_after) else max(1, int(math.ceil(decision.retry_after - EPS)))
            retry_float = round(max(0.0, decision.retry_after), 4) if not math.isinf(decision.retry_after) else -1.0
            headers = {
                "X-RateLimit-Limit": limit_header,
                "X-RateLimit-Remaining": "0",
                "Retry-After": str(retry_int),
            }
            payload = {
                "error": "rate_limited",
                "retry_after": retry_float,
            }
            self._send_json(429, payload, headers)

    def do_GET(self) -> None:  # noqa: N802
        self._handle()

    def do_POST(self) -> None:  # noqa: N802
        self._handle()

    def do_PUT(self) -> None:  # noqa: N802
        self._handle()

    def do_DELETE(self) -> None:  # noqa: N802
        self._handle()


def cmd_serve(args: argparse.Namespace) -> int:
    limiter = build_limiter(args)
    rules = CostRules.from_file(args.rules) if args.rules else None
    httpd = RateLimitHTTPServer(("127.0.0.1", args.port), limiter, rules)

    def _stop(_signum: int, _frame: Any) -> None:
        threading.Thread(target=httpd.shutdown, daemon=True).start()

    signal.signal(signal.SIGTERM, _stop)
    signal.signal(signal.SIGINT, _stop)
    try:
        httpd.serve_forever()
    finally:
        httpd.server_close()
    return 0


def add_common_algo_args(parser: argparse.ArgumentParser) -> None:
    parser.add_argument(
        "--algo",
        choices=[
            "fixed-window",
            "sliding-window-log",
            "sliding-window-counter",
            "token-bucket",
            "leaky-bucket",
        ],
    )
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--window", type=float, default=None)
    parser.add_argument("--capacity", type=float, default=None)
    parser.add_argument("--refill", type=float, default=None)
    parser.add_argument("--rate", type=float, default=None)
    parser.add_argument("--ttl", type=float, default=None)
    parser.add_argument("--rules", type=str, default=None)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="python -m app.main")
    sub = parser.add_subparsers(dest="command", required=True)

    sim_p = sub.add_parser("sim")
    sim_p.add_argument(
        "algo",
        choices=[
            "fixed-window",
            "sliding-window-log",
            "sliding-window-counter",
            "token-bucket",
            "leaky-bucket",
        ],
    )
    sim_p.add_argument("--limit", type=int, default=None)
    sim_p.add_argument("--window", type=float, default=None)
    sim_p.add_argument("--capacity", type=float, default=None)
    sim_p.add_argument("--refill", type=float, default=None)
    sim_p.add_argument("--rate", type=float, default=None)
    sim_p.add_argument("--ttl", type=float, default=None)
    sim_p.add_argument("--rules", type=str, default=None)
    sim_p.add_argument("--stats", action="store_true")

    serve_p = sub.add_parser("serve")
    serve_p.add_argument("--port", type=int, required=True)
    add_common_algo_args(serve_p)
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    try:
        if args.command == "sim":
            code = cmd_sim(args)
        elif args.command == "serve":
            if not args.algo:
                raise ValueError("serve requires --algo.")
            code = cmd_serve(args)
        else:
            raise ValueError(f"Unknown command: {args.command!r}")
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        sys.exit(1)
    sys.exit(code)


if __name__ == "__main__":
    main()
