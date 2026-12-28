"""Approval for LinkedIn posts: validated by a person in a terminal, consumed on publish.

Flow:
  1. The agent asks to publish or schedule a post. No approval exists yet, so
     the post is queued in testing/pending-posts.json and the call is refused.
  2. A person runs `python scripts/approve.py` in a terminal and types yes.
     That writes an approval in testing/approved-posts.json.
  3. The agent retries. The approval matches the exact text and time, is used
     once, and the post goes through.

An approval is bound to the text and the scheduled time. Changing either
one invalidates it.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Optional

ROOT = Path(__file__).resolve().parents[1]
DIR = ROOT / "testing"
PENDING = DIR / "pending-posts.json"
APPROVED = DIR / "approved-posts.json"


def approval_key(text: str, when: Optional[str]) -> str:
    return hashlib.sha256(f"{when or 'now'}\n{text}".encode("utf-8")).hexdigest()


def load(path: Path) -> dict:
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def save(path: Path, data: dict) -> None:
    DIR.mkdir(exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def require_approval(text: str, when: Optional[str]) -> None:
    """Pass only if a person approved exactly this text and time. The approval is used up."""
    key = approval_key(text, when)
    approved = load(APPROVED)
    if approved.get(key):
        del approved[key]
        save(APPROVED, approved)
        return
    pending = load(PENDING)
    pending[key] = {"text": text, "when": when or "immédiatement"}
    save(PENDING, pending)
    raise RuntimeError(
        "post non validé. Dans ton terminal, lance : python scripts/approve.py, "
        "puis relance la programmation."
    )
