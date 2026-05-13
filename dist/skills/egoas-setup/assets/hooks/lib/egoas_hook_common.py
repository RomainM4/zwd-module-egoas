"""
egoas_hook_common — helpers partagés par les hooks runtime egoas.

Contrat d'usage : chaque hook egoas doit appeler `ensure_utf8_streams()`
en début de fonction, puis lire son event Claude Code via `read_input()`,
et terminer par `ok()`, `warn(...)` ou `block(...)`.

Tout hook doit envelopper sa logique dans `safe_run(handler)` pour que
toute exception non prévue retombe en exit 0 silencieux (fail-open).
"""

import json
import os
import sys


def ensure_utf8_streams():
    """Reconfigure stdout/stderr en UTF-8 (Windows charmap → emoji crash)."""
    for _stream_name in ("stdout", "stderr"):
        _stream = getattr(sys, _stream_name, None)
        if _stream is not None and hasattr(_stream, "reconfigure"):
            try:
                _stream.reconfigure(encoding="utf-8", errors="replace")
            except (OSError, ValueError):
                pass


def read_input():
    """Parse stdin JSON envoyé par Claude Code. Retourne {} si vide/invalide."""
    try:
        raw = sys.stdin.read()
        if not raw.strip():
            return {}
        return json.loads(raw)
    except (ValueError, OSError):
        return {}


def project_root():
    """Racine projet — `CLAUDE_PROJECT_DIR` ou cwd."""
    return os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()


def egoas_root():
    """Racine `_egoas/` du workspace."""
    return os.path.join(project_root(), "_egoas")


def is_inside(path, root):
    """True si `path` est sous `root` après normalisation realpath + normcase.
    Gère les noms 8.3 Windows (forme courte vs forme longue) et slashs mixtes."""
    if not path or not root:
        return False
    try:
        p = os.path.normcase(os.path.realpath(path))
        r = os.path.normcase(os.path.realpath(root))
        return p == r or p.startswith(r + os.sep)
    except (OSError, ValueError):
        return False


def block(message, rule=None):
    """Action bloquée. Exit 1 + stderr."""
    prefix = f"🔴 egoas {rule} : " if rule else "🔴 egoas : "
    sys.stderr.write(prefix + message + "\n")
    sys.exit(1)


def warn(message, rule=None):
    """Avertissement non-bloquant. Exit 2 + stderr."""
    prefix = f"🟡 egoas {rule} : " if rule else "🟡 egoas : "
    sys.stderr.write(prefix + message + "\n")
    sys.exit(2)


def ok():
    """Action autorisée, pas de remontée. Exit 0."""
    sys.exit(0)


def safe_run(handler):
    """Wrapper fail-open : toute exception non prévue → exit 0 silencieux."""
    ensure_utf8_streams()
    try:
        handler()
    except SystemExit:
        raise
    except BaseException:
        try:
            sys.exit(0)
        except SystemExit:
            raise
