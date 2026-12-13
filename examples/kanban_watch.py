#!/usr/bin/env python3
"""Read-only polling example, not a service.

Run with terminal(background=True, notify=['KANBAN_UPDATE']) or equivalent.
The startup summary can trigger the first match. Polling may miss transitions.
"""
import json
import os
import shutil
import subprocess
import time
from collections import Counter

BOARD = os.environ.get("HERMES_KANBAN_BOARD", "hermes-lab")
CMD = [shutil.which("hermes") or "hermes", "kanban", "--board", BOARD, "list", "--json"]


def snapshot():
    result = subprocess.run(CMD, check=True, capture_output=True, encoding="utf-8", timeout=30)
    tasks = json.loads(result.stdout)
    if not isinstance(tasks, list):
        raise ValueError("expected a list")
    statuses = {}
    for task in tasks:
        key, status = task["id"], task["status"]
        if not isinstance(key, str) or not isinstance(status, str) or key in statuses:
            raise ValueError("invalid task")
        statuses[key] = status
    return statuses


def main():
    previous = None
    while True:
        try:
            current = snapshot()
        except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError) as exc:
            # Never forward CLI output, local paths or card text to notifications.
            print(f"KANBAN_UPDATE watcher error: {type(exc).__name__}", flush=True)
        else:
            if previous is None:
                counts = Counter(current.values())
                summary = ", ".join(f"{s}={counts[s]}" for s in sorted(counts))
                print(f"KANBAN_UPDATE watcher started; {summary or 'empty'}", flush=True)
            else:
                for key, status in current.items():
                    if key not in previous:
                        print(f"KANBAN_UPDATE + {key} {status}", flush=True)
                    elif previous[key] != status:
                        print(f"KANBAN_UPDATE {key} {previous[key]} -> {status}", flush=True)
                for key in previous.keys() - current.keys():
                    print(f"KANBAN_UPDATE - {key}", flush=True)
            previous = current
        time.sleep(30)


if __name__ == "__main__":
    main()
