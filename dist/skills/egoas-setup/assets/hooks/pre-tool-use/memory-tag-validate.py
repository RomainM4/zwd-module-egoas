"""
memory-tag-validate — PreToolUse/Write|Edit, non-bloquant (warn).

Détecte les tags `[agent][propose-curated:*]` et `[agent][propose-egoas-context]`
malformés à l'écriture sur `_egoas/memory/daily/*.md`. Émet warn() exit 2
sans bloquer l'écriture. Le scan post-cure du master (egoas-memory-cure étape 1)
reste filet de sécurité pour éditions hors Claude Code.

Cf. egoas-context.md §M Tags de proposition.
"""

import os
import re
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lib"))

from egoas_hook_common import ensure_utf8_streams, ok, read_input, safe_run, warn

VALID_TYPES = ("decisions", "idioms", "bugfixes", "user-preferences")

ANY_PROPOSE = re.compile(r"\[propose-(curated|egoas-context)[^\]]*\]")
PROPOSE_WITH_AGENT = re.compile(
    r"\[(?P<agent>[a-z][a-z0-9_-]*)\]\[propose-(?P<kind>curated|egoas-context)(?P<suffix>[^\]]*)\]"
)


def is_daily_file(path):
    if not path:
        return False
    norm = path.replace("\\", "/").lower()
    return "/_egoas/memory/daily/" in norm and norm.endswith(".md")


def detect_malformed(content):
    """Return list of (line_no, snippet, reason) for malformed tags."""
    issues = []
    for line_no, line in enumerate(content.splitlines(), 1):
        if "propose-" not in line:
            continue
        for match in ANY_PROPOSE.finditer(line):
            tag_block = match.group(0)
            line_idx = match.start()
            agent_match = PROPOSE_WITH_AGENT.search(line[max(0, line_idx - 40):line_idx + len(tag_block)])
            if not agent_match:
                issues.append((line_no, tag_block, "préfixe [agent] manquant"))
                continue
            kind = agent_match.group("kind")
            suffix = agent_match.group("suffix") or ""
            if kind == "curated":
                if not suffix.startswith(":"):
                    issues.append((line_no, agent_match.group(0), "suffixe :type manquant (decisions/idioms/bugfixes/user-preferences attendu)"))
                    continue
                type_value = suffix[1:]
                if type_value not in VALID_TYPES:
                    issues.append((line_no, agent_match.group(0), f"suffixe :{type_value} invalide (attendu : {', '.join(VALID_TYPES)})"))
            elif kind == "egoas-context":
                if suffix:
                    issues.append((line_no, agent_match.group(0), f"suffixe inattendu : '{suffix}' (propose-egoas-context ne porte pas de suffixe)"))
    return issues


def main():
    ensure_utf8_streams()
    event = read_input()
    if event.get("tool_name") not in ("Write", "Edit"):
        ok()
    tool_input = event.get("tool_input") or {}
    file_path = tool_input.get("file_path") or ""
    if not is_daily_file(file_path):
        ok()
    content = tool_input.get("content") or tool_input.get("new_string") or ""
    if "propose-" not in content:
        ok()
    issues = detect_malformed(content)
    if not issues:
        ok()
    lines = [f"tags malformés détectés dans {os.path.basename(file_path)} (écriture poursuivie) :"]
    for line_no, snippet, reason in issues[:5]:
        lines.append(f"  L{line_no} : {snippet} → {reason}")
    if len(issues) > 5:
        lines.append(f"  (+ {len(issues) - 5} autres — corrige tous les tags avant la prochaine cure)")
    lines.append("Format attendu : [agent][propose-curated:(decisions|idioms|bugfixes|user-preferences)] ou [agent][propose-egoas-context]")
    warn("\n".join(lines), rule="memory-tag-validate")


if __name__ == "__main__":
    safe_run(main)
