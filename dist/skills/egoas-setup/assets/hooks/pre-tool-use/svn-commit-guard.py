"""
svn-commit-guard — PreToolUse/Bash, bloquant.

Bloque toute tentative de commit/push/delete VCS par un agent. Le commit
reste à la main de l'opérateur (cf. egoas-context.md §5).

Le driver VCS est lu depuis `_egoas/integrations.yaml > vcs.driver`. Si non
configuré ou `none` → hook désactivé silencieusement (exit 0).

Drivers supportés : git (défaut), svn, hg.
"""

import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))

from egoas_hook_common import block, ok, project_root, read_input, safe_run

# Patterns par driver — bloquent les actions destructrices/publiques uniquement.
# Les opérations en lecture (status, log, diff, info) ne sont jamais bloquées.
PATTERNS = {
    "git": re.compile(r"\bgit\s+(commit|push|reset\s+--hard|tag\s+-d)\b", re.IGNORECASE),
    "svn": re.compile(r"\bsvn\s+(commit|ci|push|delete|del|rm)\b", re.IGNORECASE),
    "hg": re.compile(r"\bhg\s+(commit|push|strip|backout)\b", re.IGNORECASE),
}


def read_vcs_driver():
    """Read vcs.driver from _egoas/integrations.yaml. Defaults to 'git'."""
    integrations_path = os.path.join(project_root(), "_egoas", "integrations.yaml")
    if not os.path.isfile(integrations_path):
        return "git"
    try:
        with open(integrations_path, "r", encoding="utf-8", errors="replace") as f:
            content = f.read()
    except OSError:
        return "git"
    # Lightweight YAML parse — avoids PyYAML dep at hook runtime.
    in_vcs = False
    for line in content.splitlines():
        stripped = line.strip()
        if stripped.startswith("vcs:"):
            in_vcs = True
            continue
        if in_vcs:
            if stripped and not line.startswith((" ", "\t")):
                # Left vcs section.
                in_vcs = False
                continue
            if stripped.startswith("driver:"):
                value = stripped.split(":", 1)[1].strip().strip("'\"")
                return value or "git"
    return "git"


def main():
    event = read_input()
    if event.get("tool_name") != "Bash":
        ok()
    command = (event.get("tool_input") or {}).get("command") or ""
    driver = read_vcs_driver()
    if driver == "none":
        ok()
    pattern = PATTERNS.get(driver)
    if pattern is None:
        ok()
    if pattern.search(command):
        block(
            f"opération `{driver}` destructive bloquée — le commit reste à la main de l'opérateur.\n"
            f"  Si confirmation explicite reçue, exécuter la commande hors agent.",
            rule="svn-commit-guard",
        )
    ok()


if __name__ == "__main__":
    safe_run(main)
