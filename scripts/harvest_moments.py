#!/usr/bin/env python3
"""Mine "moments" from Claude Code session transcripts for `df harvest`.

A moment is one of the user's own messages that shows judgement: a correction
("no, do X instead"), a decision (an answer to a multiple-choice question), or a
question. Moments are evidence for the user to reflect on. This script never
writes to a vault and never drafts a problem + solution pair.

Stdlib only. Run with `python3 -I`.

    python3 -I scripts/harvest_moments.py                 # since last run (default 1d on first run)
    python3 -I scripts/harvest_moments.py --since 7d
    python3 -I scripts/harvest_moments.py --since 2026-01-05 --max 10
    python3 -I scripts/harvest_moments.py --count          # print only the number of unseen moments
    python3 -I scripts/harvest_moments.py --mark-seen <uuid> [<uuid> ...]
    python3 -I scripts/harvest_moments.py --mark-session <session id>   # all of one session's moments

Output: one JSON object per line:
    {"uuid", "ts", "session_title", "cwd_tail", "kind", "quote"}
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

DEFAULT_DIR = "~/.claude/projects"
DEFAULT_STATE = "~/.claude/state/df-harvest.json"
QUOTE_MAX = 200
MIN_LEN = 15
FIRST_RUN_WINDOW = timedelta(days=1)

WRAPPER = re.compile(r"^\s*<(command-name|command-message|command-args|local-command-[a-z]+|system-reminder|task-notification|bash-[a-z]+)\b")
ANSWER = re.compile(r"^\s*(Your questions have been answered|User has answered)")
CORRECTION = re.compile(
    r"(不对|不是|不要|别再|别用|应该|而不是|错了|搞错|instead|don't|do not|\bno,|\bnope\b|wrong|actually|not what i|stop )",
    re.IGNORECASE,
)
QUESTION_START = re.compile(r"^\s*(why|how|what if|should|is it|为什么|怎么|如何|是否|能不能|要不要)", re.IGNORECASE)
RANK = {"correction": 0, "decision": 1, "question": 2}


def parse_since(value: str | None, last_run: str | None, now: datetime) -> datetime:
    if value:
        m = re.fullmatch(r"(\d+)d", value)
        if m:
            return now - timedelta(days=int(m.group(1)))
        dt = datetime.fromisoformat(value)
        return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)
    if last_run:
        return datetime.fromisoformat(last_run)
    return now - FIRST_RUN_WINDOW


def load_state(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return {"last_run": data.get("last_run"), "seen": list(data.get("seen", []))}
    except (OSError, ValueError):
        return {"last_run": None, "seen": []}


def save_state(path: Path, state: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    state["seen"] = state["seen"][-5000:]  # bounded
    path.write_text(json.dumps(state, ensure_ascii=False, indent=1), encoding="utf-8")


def user_text(record: dict) -> tuple[str | None, bool]:
    """Return (text, is_answer). text is None when the turn is not the user's own words."""
    content = (record.get("message") or {}).get("content")
    if isinstance(content, str):
        return content, False
    if not isinstance(content, list):
        return None, False
    texts = []
    for block in content:
        if not isinstance(block, dict):
            continue
        if block.get("type") == "text":
            texts.append(block.get("text", ""))
        elif block.get("type") == "tool_result":
            inner = block.get("content")
            if isinstance(inner, list):
                inner = " ".join(b.get("text", "") for b in inner if isinstance(b, dict))
            if isinstance(inner, str) and ANSWER.match(inner):
                return inner, True
    return ("\n".join(texts) if texts else None), False


def classify(text: str, is_answer: bool) -> str | None:
    if is_answer:
        return "decision"
    if CORRECTION.search(text):
        return "correction"
    stripped = text.strip()
    if stripped.endswith(("?", "？")) or QUESTION_START.match(stripped):
        return "question"
    return None


def clean_quote(text: str, is_answer: bool) -> str:
    if is_answer:
        text = ANSWER.sub("", text).lstrip(": ")
    text = re.sub(r"\s+", " ", text).strip()
    return text if len(text) <= QUOTE_MAX else text[: QUOTE_MAX - 1] + "…"


def scan_file(path: Path, since: datetime) -> list[dict]:
    title_custom = title_ai = None
    found = []
    try:
        fh = path.open(encoding="utf-8")
    except OSError:
        return []
    with fh:
        for line in fh:
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            kind_of = rec.get("type")
            if kind_of == "custom-title":
                title_custom = rec.get("customTitle") or title_custom
                continue
            if kind_of == "ai-title":
                title_ai = rec.get("aiTitle") or title_ai
                continue
            if kind_of != "user" or rec.get("isMeta") or rec.get("isSidechain"):
                continue
            if str(rec.get("entrypoint", "")).startswith("sdk"):
                continue  # scripted `claude -p` runs: prompts written by a script, not the user
            ts = rec.get("timestamp")
            try:
                when = datetime.fromisoformat(ts.replace("Z", "+00:00"))
            except (AttributeError, ValueError):
                continue
            if when < since:
                continue
            text, is_answer = user_text(rec)
            if not text or WRAPPER.match(text) or len(text.strip()) < MIN_LEN:
                continue
            kind = classify(text, is_answer)
            if not kind:
                continue
            found.append({
                "uuid": rec.get("uuid"),
                "ts": when.isoformat(),
                "cwd_tail": Path(rec.get("cwd") or "").name,
                "kind": kind,
                "quote": clean_quote(text, is_answer),
            })
    title = title_custom or title_ai
    for m in found:
        m["session_title"] = title or m["cwd_tail"]
    return found


def mine(root: Path, since: datetime, seen: set[str]) -> list[dict]:
    cutoff = since.timestamp()
    moments = []
    for path in root.glob("*/*.jsonl"):
        try:
            if path.stat().st_mtime < cutoff:
                continue
        except OSError:
            continue
        moments.extend(m for m in scan_file(path, since) if m["uuid"] and m["uuid"] not in seen)
    # dedupe identical quotes (same prompt re-sent), keep newest
    moments.sort(key=lambda m: m["ts"], reverse=True)
    uniq, keys = [], set()
    for m in moments:
        if m["quote"] in keys:
            continue
        keys.add(m["quote"])
        uniq.append(m)
    uniq.sort(key=lambda m: (RANK[m["kind"]], -datetime.fromisoformat(m["ts"]).timestamp()))
    return uniq


def session_moments(root: Path, session_id: str) -> list[str]:
    """Uuids of every moment in one session's transcript ([] when it isn't found)."""
    if not re.fullmatch(r"[A-Za-z0-9_-]+", session_id):
        return []
    epoch = datetime.fromtimestamp(0, timezone.utc)
    return [m["uuid"] for path in root.glob(f"*/{session_id}.jsonl") for m in scan_file(path, epoch) if m["uuid"]]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--dir", default=os.environ.get("TRANSCRIPTS_DIR", DEFAULT_DIR))
    ap.add_argument("--state", default=os.environ.get("HARVEST_STATE_FILE", DEFAULT_STATE))
    ap.add_argument("--since", help="Nd or ISO date/time; default = last run (first run: 1d)")
    ap.add_argument("--max", type=int, default=5)
    ap.add_argument("--count", action="store_true", help="print only the number of unseen moments")
    ap.add_argument("--mark-seen", nargs="+", metavar="UUID", help="mark moments seen and update last_run")
    ap.add_argument("--mark-session", metavar="ID",
                    help="mark every moment of one session seen; last_run stays, so other sessions' moments still show")
    args = ap.parse_args(argv)

    state_path = Path(os.path.expanduser(args.state))
    state = load_state(state_path)
    now = datetime.now(timezone.utc)

    if args.mark_seen:
        state["seen"].extend(u for u in args.mark_seen if u not in state["seen"])
        state["last_run"] = now.isoformat()
        save_state(state_path, state)
        return 0

    if args.mark_session is not None:
        seen = set(state["seen"])
        new = [u for u in session_moments(Path(os.path.expanduser(args.dir)), args.mark_session) if u not in seen]
        if new:
            state["seen"].extend(new)
            save_state(state_path, state)
        return 0

    since = parse_since(args.since, state["last_run"], now)
    moments = mine(Path(os.path.expanduser(args.dir)), since, set(state["seen"]))
    if args.count:
        print(len(moments))
        return 0
    for m in moments[: max(args.max, 0)]:
        print(json.dumps({k: m[k] for k in ("uuid", "ts", "session_title", "cwd_tail", "kind", "quote")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
