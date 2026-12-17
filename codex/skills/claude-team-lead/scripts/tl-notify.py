"""Notify a Codex lead in herdr when a worker needs attention (Linux and macOS)."""

import argparse
import fcntl
import json
import os
from pathlib import Path
import re
import subprocess
import time


def snapshot(repo, pane):
    result = subprocess.run(["herdr", "agent", "list"], check=True,
                            capture_output=True, timeout=10)
    agents = json.loads(result.stdout)["result"]["agents"]
    if not any(a.get("pane_id") == pane and a.get("agent") == "codex"
               and Path(a.get("cwd") or "").resolve() == repo for a in agents):
        raise SystemExit("The lead pane is no longer running Codex in this checkout")
    root = repo.with_name(repo.name + ".worktrees")
    states = {}
    for agent in agents:
        name = agent.get("name") or ""
        if agent.get("pane_id") == pane or not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_.-]*", name):
            continue
        if root not in Path(agent.get("cwd") or "").resolve().parents:
            continue
        state = agent.get("agent_status")
        if state in ("working", "idle", "done", "blocked", "unknown"):
            states[name] = state
    return states


def changes(previous, current):
    for name, old in previous.items():
        new = current.get(name, "gone")
        if old == new or new == "working":
            continue
        if new in ("done", "idle") and old != "working":
            continue
        yield f"{name}: {new}"


def watch(repo, pane, dry_run):
    previous = {}
    pending = []
    while True:
        try:
            current = snapshot(repo, pane)
            pending.extend(changes(previous, current))
            previous = current
            if pending:
                message = "[tl-notify] " + ", ".join(pending)
                if dry_run:
                    print(message, flush=True)
                else:
                    subprocess.run(["herdr", "agent", "prompt", pane, message],
                                   check=True, stdout=subprocess.DEVNULL, timeout=10)
                pending.clear()
        except (subprocess.SubprocessError, ValueError, KeyError) as error:
            print(f"Retrying after herdr error: {error}", flush=True)
        time.sleep(15)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("repo", type=Path)
    parser.add_argument("pane", nargs="?", default=os.getenv("HERDR_PANE_ID"))
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    repo = args.repo.resolve()
    if not args.pane or not (repo / ".git").exists():
        parser.error("Pass a Git checkout and a lead pane ID")
    if args.dry_run:
        return watch(repo, args.pane, True)

    pidfile = repo / ".pm/tl-notify.pid"
    pidfile.parent.mkdir(exist_ok=True)
    if pidfile.parent.is_symlink():
        parser.error("Refusing to write through a .pm symlink")
    fd = os.open(pidfile, os.O_WRONLY | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, "w") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            parser.error("A notifier is already running for this repo")
        if os.fstat(fd).st_nlink != 1:
            parser.error("Expected a private PID file")
        lock.truncate(0)
        lock.write(f"{os.getpid()}\n")
        lock.flush()
        watch(repo, args.pane, False)


if __name__ == "__main__":
    main()
