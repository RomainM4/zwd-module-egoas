"""
merge-hooks-settings.py — Merge des hooks egoas dans .claude/settings.json.

Comportement :
1. Charger le settings.json cible (créer si absent).
2. Détecter les entrées hooks pré-existantes pointant `_egoas/hooks/` →
   warning CLI explicite (overwrite à venir).
3. Charger settings.template.json (asset bundle).
4. Substituer le placeholder {python} par --python <launcher>.
5. Pour chaque event présent dans le template : retirer du target les
   entrées hook[].command pointant `_egoas/hooks/`, puis injecter les
   entrées du template (substituées). Préserver tout le reste.
6. Sauvegarder en JSON indenté 2 espaces, UTF-8, retour ligne final.

Idempotent : relance sans effet si état déjà cohérent.

Sur Windows sans python3, utiliser `py -3` à la place.
"""

import argparse
import json
import os
import sys


PLACEHOLDER = "{python}"
HOOK_SIGIL = "_egoas/hooks/"


def load_json(path):
    if not os.path.exists(path):
        return {}
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f) or {}
    except (OSError, ValueError) as exc:
        sys.stderr.write(f"ERREUR : impossible de lire {path} : {exc}\n")
        sys.exit(1)


def save_json(path, data):
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")


def substitute_python(template_data, launcher):
    """Remplace toutes les occurrences de {python} dans les commandes."""
    hooks_block = template_data.get("hooks") or {}
    for entries in hooks_block.values():
        for entry in entries or []:
            for hook_def in entry.get("hooks") or []:
                cmd = hook_def.get("command")
                if isinstance(cmd, str) and PLACEHOLDER in cmd:
                    hook_def["command"] = cmd.replace(PLACEHOLDER, launcher)
    return template_data


def detect_existing_egoas_hooks(target_hooks):
    """Compte les entrées hook[].command qui réfèrent _egoas/hooks/."""
    count = 0
    for entries in (target_hooks or {}).values():
        for entry in entries or []:
            for hook_def in entry.get("hooks") or []:
                cmd = hook_def.get("command") or ""
                if HOOK_SIGIL in cmd:
                    count += 1
    return count


def filter_out_egoas(entries):
    """Retire les hook[].command qui réfèrent _egoas/hooks/. Conserve les
    entrées utilisateur sur le même event mais pointant ailleurs."""
    filtered = []
    for entry in entries or []:
        kept_hooks = [
            h for h in (entry.get("hooks") or [])
            if HOOK_SIGIL not in (h.get("command") or "")
        ]
        if kept_hooks:
            new_entry = dict(entry)
            new_entry["hooks"] = kept_hooks
            filtered.append(new_entry)
    return filtered


def merge_hooks(target, template):
    target_hooks = target.get("hooks") or {}
    template_hooks = template.get("hooks") or {}

    pre_count = detect_existing_egoas_hooks(target_hooks)
    if pre_count > 0:
        sys.stderr.write(
            f"[WARN] {pre_count} entree(s) hook egoas pre-existante(s) detectee(s) - "
            f"ecrasement de la section _egoas/hooks/ par le template courant.\n"
        )

    for event_name, template_entries in template_hooks.items():
        existing = filter_out_egoas(target_hooks.get(event_name) or [])
        target_hooks[event_name] = existing + (template_entries or [])

    target["hooks"] = target_hooks
    return target


def main():
    parser = argparse.ArgumentParser(description="Merge hooks egoas dans .claude/settings.json")
    parser.add_argument("--target", required=True, help="Path vers {project-root}/.claude/settings.json")
    parser.add_argument("--template", required=True, help="Path vers ./assets/hooks/settings.template.json")
    parser.add_argument("--python", required=True, help="Launcher Python détecté (ex: 'py -3', 'python3')")
    args = parser.parse_args()

    target = load_json(args.target)
    template = load_json(args.template)
    if not template:
        sys.stderr.write(f"ERREUR : template introuvable ou vide : {args.template}\n")
        sys.exit(1)

    template = substitute_python(template, args.python.strip())
    merged = merge_hooks(target, template)
    save_json(args.target, merged)
    print(f"[merge-hooks-settings] hooks egoas mergés dans {args.target} (launcher : {args.python})")


if __name__ == "__main__":
    main()
