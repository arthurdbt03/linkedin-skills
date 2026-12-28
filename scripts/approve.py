#!/usr/bin/env python3
"""Validate queued LinkedIn posts. Run it yourself, in a terminal, before the post is scheduled.

    python scripts/approve.py

Each pending post is shown in full with its time. You type yes or no.
Refuses to run without an interactive terminal, so an agent cannot approve.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from lib.post_approval import APPROVED, PENDING, load, save  # noqa: E402


def main() -> int:
    if not sys.stdin.isatty():
        print("✗ la validation se fait dans un terminal que tu lances toi-même", file=sys.stderr)
        return 2
    pending = load(PENDING)
    if not pending:
        print("Rien à valider.")
        return 0
    approved = load(APPROVED)
    for key, item in list(pending.items()):
        print("=" * 60)
        print(item["text"])
        print("=" * 60)
        print(f"Publication prévue : {item['when']}")
        answer = input("Valider ce post exactement tel quel ? [yes/no]: ").strip().lower()
        if answer in {"yes", "y", "oui"}:
            approved[key] = True
            print("✓ validé")
        else:
            print("✗ refusé")
        del pending[key]
    save(APPROVED, approved)
    save(PENDING, pending)
    return 0


if __name__ == "__main__":
    sys.exit(main())
