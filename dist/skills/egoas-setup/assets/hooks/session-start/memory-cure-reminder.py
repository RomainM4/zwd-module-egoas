"""
memory-cure-reminder — SessionStart, suggestif.

Détecte la dette de curation au démarrage de session : compte les
markers `[propose-curated:*]` dans `_egoas/memory/daily/*.md` non
encore promus depuis la dernière entrée de `cure-log.md`.

Algorithme :
1. Parser la dernière date dans `_egoas/memory/cure-log.md` (regex
   `^##\\s+(\\d{4}-\\d{2}-\\d{2})`). Fallback : mtime de `_egoas/memory/`.
2. Lister `_egoas/memory/daily/*.md` avec mtime > last_cure.
3. Compter les markers `\\[propose-curated:[a-z-]+\\]`.
4. Si markers ≥ 1 ET delta_jours ≥ 2 → stdout compact (≤ 6 lignes).
5. Sinon → exit 0 silencieux.

Le hook ne mute jamais la mémoire. Seule `/egoas-memory-cure` (master)
est autorisée à écrire dans `_egoas/memory/curated/`.
"""

import datetime as dt
import glob
import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))

from egoas_hook_common import ok, read_input, safe_run, egoas_root

CURE_DATE_RE = re.compile(r"^##\s+(\d{4}-\d{2}-\d{2})", re.MULTILINE)
MARKER_RE = re.compile(r"\[propose-curated:[a-z][a-z0-9-]*\]")
MIN_DAYS_GAP = 2
MIN_MARKERS = 1


def parse_last_cure_date(cure_log_path, memory_dir):
    if os.path.exists(cure_log_path):
        try:
            with open(cure_log_path, "r", encoding="utf-8", errors="replace") as f:
                content = f.read()
        except OSError:
            content = ""
        dates = CURE_DATE_RE.findall(content)
        if dates:
            try:
                return dt.date.fromisoformat(max(dates))
            except ValueError:
                pass
    if os.path.isdir(memory_dir):
        try:
            mtime = os.path.getmtime(memory_dir)
            return dt.date.fromtimestamp(mtime)
        except OSError:
            pass
    return None


def scan_daily(daily_dir, last_cure):
    if not os.path.isdir(daily_dir):
        return []
    last_ts = None
    if last_cure is not None:
        last_ts = dt.datetime(last_cure.year, last_cure.month, last_cure.day).timestamp()
    results = []
    for path in sorted(glob.glob(os.path.join(daily_dir, "*.md"))):
        try:
            mtime = os.path.getmtime(path)
        except OSError:
            continue
        if last_ts is not None and mtime <= last_ts:
            continue
        try:
            with open(path, "r", encoding="utf-8", errors="replace") as f:
                content = f.read()
        except OSError:
            continue
        markers = MARKER_RE.findall(content)
        if markers:
            results.append((os.path.basename(path), len(markers)))
    return results


def main():
    read_input()
    memory_dir = os.path.join(egoas_root(), "memory")
    cure_log = os.path.join(memory_dir, "cure-log.md")
    daily_dir = os.path.join(memory_dir, "daily")

    if not os.path.isdir(memory_dir):
        ok()

    last_cure = parse_last_cure_date(cure_log, memory_dir)
    today = dt.date.today()
    delta_days = (today - last_cure).days if last_cure else None
    if last_cure is not None and delta_days is not None and delta_days < MIN_DAYS_GAP:
        ok()

    findings = scan_daily(daily_dir, last_cure)
    total = sum(count for _, count in findings)
    if total < MIN_MARKERS:
        ok()

    last_cure_str = last_cure.isoformat() if last_cure else "inconnue"
    delta_str = f"{delta_days} jours" if delta_days is not None else "inconnu"
    lines = [
        f"🟡 egoas — dette de curation : {total} propositions [propose-curated:*] non promues",
    ]
    for filename, count in findings[:5]:
        lines.append(f"  · {count} dans daily/{filename}")
    lines.append(f"  · Dernière cure : {last_cure_str} ({delta_str})")
    lines.append("→ Lance /egoas-memory-cure (autorité master) avant que la dette n'efface")
    lines.append("  des décisions importantes au prochain démarrage de session.")
    sys.stdout.write("\n".join(lines) + "\n")
    ok()


if __name__ == "__main__":
    safe_run(main)
