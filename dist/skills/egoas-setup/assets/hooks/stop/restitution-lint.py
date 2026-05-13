"""
restitution-lint — Stop, warn-only.

Lint la dernière réponse assistant (transcript JSONL) selon §R + §AP :
- §R.1 / §AP : ≥ 3 items énumérés sans aucun tableau
- §R.3      : aucune icône d'action 🟢 🟡 🔴 ⚪
- §R.4      : ≥ 2 fichiers cités sans aucun lien markdown

Mitigations §17 token-budget :
1. Skip si réponse < 80 caractères (accusé-réception)
2. Skip si réponse purement question (`?` final + < 200 chars)
3. Format compact : 1 ligne par lint, max 3 lints groupés
4. Throttling intra-session : si même lint déjà émis ≤ 2 tours plus
   tôt, skip (state `/tmp/egoas-rlint-<session_id>.json`)
"""

import json
import os
import re
import sys
import tempfile

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))

from egoas_hook_common import ok, read_input, safe_run, warn

ACTION_ICONS = ("🟢", "🟡", "🔴", "⚪")
FILE_EXT_RE = re.compile(
    r"(?<![\w/])[\w./\\-]+?\.(md|yaml|yml|json|py|ps1|cs|c|cpp|h|hpp|asm|s|js|ts|jsx|tsx|nsi|nsh|iss)\b",
    re.IGNORECASE,
)
MD_LINK_RE = re.compile(r"\[[^\]]+\]\([^)]+\)")
TABLE_RE = re.compile(r"^\s*\|.+\|\s*$", re.MULTILINE)
LIST_ITEM_RE = re.compile(r"^\s*(?:[-*]|\d+\.)\s+", re.MULTILINE)
THROTTLE_TURNS = 2


def read_last_assistant(transcript_path):
    """Lit le dernier message assistant du transcript JSONL. Best-effort."""
    if not transcript_path or not os.path.exists(transcript_path):
        return ""
    try:
        with open(transcript_path, "r", encoding="utf-8", errors="replace") as f:
            lines = f.readlines()
    except (OSError, ValueError):
        return ""
    for line in reversed(lines):
        line = line.strip()
        if not line:
            continue
        try:
            evt = json.loads(line)
        except ValueError:
            continue
        role = evt.get("role") or evt.get("type")
        if role != "assistant":
            continue
        content = evt.get("content") or evt.get("text") or ""
        if isinstance(content, list):
            parts = []
            for item in content:
                if isinstance(item, dict):
                    parts.append(item.get("text") or "")
                elif isinstance(item, str):
                    parts.append(item)
            content = "\n".join(parts)
        if isinstance(content, str) and content.strip():
            return content
    return ""


def is_pure_question(text):
    stripped = text.strip()
    return stripped.endswith("?") and len(stripped) < 200


def lint_table(text):
    items = LIST_ITEM_RE.findall(text)
    if len(items) < 3:
        return False
    if TABLE_RE.search(text):
        return False
    return True


def lint_action_icon(text):
    return not any(icon in text for icon in ACTION_ICONS)


def lint_file_links(text):
    file_mentions = FILE_EXT_RE.findall(text)
    if len(file_mentions) < 2:
        return False
    return not MD_LINK_RE.search(text)


def throttle_state_path(session_id):
    safe_id = re.sub(r"[^A-Za-z0-9_-]", "_", session_id or "default")[:64]
    return os.path.join(tempfile.gettempdir(), f"egoas-rlint-{safe_id}.json")


def load_throttle(state_path):
    try:
        with open(state_path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {"turn": 0, "lints": {}}


def save_throttle(state_path, data):
    try:
        with open(state_path, "w", encoding="utf-8") as f:
            json.dump(data, f)
    except OSError:
        pass


def main():
    event = read_input()
    text = read_last_assistant(event.get("transcript_path"))
    if len(text.strip()) < 80:
        ok()
    if is_pure_question(text):
        ok()

    flags = []
    if lint_table(text):
        flags.append(("R1", "§R.1 table absente"))
    if lint_action_icon(text):
        flags.append(("R3", "§R.3 icône absente"))
    if lint_file_links(text):
        flags.append(("R4", "§R.4 liens absents"))
    if not flags:
        ok()

    state_path = throttle_state_path(event.get("session_id"))
    state = load_throttle(state_path)
    state["turn"] = int(state.get("turn", 0)) + 1
    current_turn = state["turn"]
    lints_state = state.setdefault("lints", {})

    fresh = []
    for code, message in flags:
        last_seen = lints_state.get(code)
        if last_seen is not None and (current_turn - int(last_seen)) <= THROTTLE_TURNS:
            continue
        lints_state[code] = current_turn
        fresh.append(message)

    save_throttle(state_path, state)

    if not fresh:
        ok()

    summary = " / ".join(fresh[:3])
    warn(summary, rule="restitution-lint")


if __name__ == "__main__":
    safe_run(main)
