#!/usr/bin/env python3
"""merge-config.py — Merge config egoas dans BMad TOML (custom/).

Pattern anti-zombie : pour chaque table [egoas] existante dans
_bmad/custom/config.toml et _bmad/custom/config.user.toml, supprime
les clés obsoletes (non listées dans module.yaml) et met à jour /
crée les nouvelles. Préserve commentaires opérateur via tomlkit.

Lecture seule sur _bmad/config.toml + _bmad/config.user.toml (managed
par BMad installer). Écriture exclusivement dans custom/ (jamais
touché par BMad).

Usage :
    python3 merge-config.py \\
        --config-path "{project-root}/_bmad/config.toml" \\
        --custom-config-path "{project-root}/_bmad/custom/config.toml" \\
        --user-config-path "{project-root}/_bmad/config.user.toml" \\
        --custom-user-config-path "{project-root}/_bmad/custom/config.user.toml" \\
        --module-yaml ./assets/module.yaml \\
        --answers {temp-file-json}

Sur Windows sans python3, utiliser 'py -3' à la place.

Prérequis : Python ≥ 3.11 (tomllib stdlib) + PyYAML + tomlkit.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

# Force UTF-8 sur stdout/stderr (Windows console CP1252 sinon).
for stream in (sys.stdout, sys.stderr):
    if hasattr(stream, "reconfigure"):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, OSError):
            pass

if sys.version_info < (3, 11):
    sys.stderr.write("ERREUR : Python ≥ 3.11 requis (tomllib stdlib). Version actuelle : "
                     f"{sys.version_info.major}.{sys.version_info.minor}\n")
    sys.exit(2)

try:
    import tomllib
except ImportError:
    sys.stderr.write("ERREUR : tomllib introuvable (Python ≥ 3.11 requis).\n")
    sys.exit(2)

try:
    import tomlkit
except ImportError:
    sys.stderr.write("ERREUR : module tomlkit requis. Installer : pip install tomlkit\n")
    sys.exit(2)

try:
    import yaml
except ImportError:
    sys.stderr.write("ERREUR : module PyYAML requis (lecture module.yaml asset). Installer : pip install PyYAML\n")
    sys.exit(2)


def load_toml_managed(path: Path) -> dict:
    """Lecture seule (tomllib stdlib) — utilisé pour validation BMad présent."""
    if not path.exists():
        return {}
    with path.open("rb") as f:
        return tomllib.load(f)


def load_or_create_custom_doc(path: Path):
    """Lecture/création doc tomlkit (préserve commentaires)."""
    if path.exists():
        return tomlkit.parse(path.read_text(encoding="utf-8"))
    return tomlkit.document()


def load_yaml(path: Path) -> dict:
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def upsert_egoas_table(doc, module_code: str, expected_keys: set, new_values: dict) -> None:
    """Anti-zombie in-place :
    - Si [<module_code>] existe : supprime keys obsoletes (pas dans expected_keys), upsert new_values.
    - Sinon : crée la table et populate.
    Préserve les commentaires entourant la table (tomlkit).
    """
    if module_code in doc:
        existing_keys = list(doc[module_code].keys())
        for k in existing_keys:
            if k not in expected_keys:
                del doc[module_code][k]
        for k, v in new_values.items():
            doc[module_code][k] = v
    else:
        table = tomlkit.table()
        for k, v in new_values.items():
            table[k] = v
        doc[module_code] = table


def main() -> None:
    parser = argparse.ArgumentParser(description="Merge module config dans BMad custom/ (TOML, anti-zombie, préserve commentaires).")
    parser.add_argument("--config-path", required=True, help="_bmad/config.toml (managed BMad, lecture seule pour validation)")
    parser.add_argument("--custom-config-path", required=True, help="_bmad/custom/config.toml (écriture team)")
    parser.add_argument("--user-config-path", required=True, help="_bmad/config.user.toml (managed BMad, lecture seule)")
    parser.add_argument("--custom-user-config-path", required=True, help="_bmad/custom/config.user.toml (écriture personal)")
    parser.add_argument("--module-yaml", required=True, help="Path to module.yaml (asset interne au skill, reste YAML)")
    parser.add_argument("--answers", required=True, help="Path to temp JSON file with operator answers")
    args = parser.parse_args()

    config_path = Path(args.config_path)
    custom_config_path = Path(args.custom_config_path)
    custom_user_config_path = Path(args.custom_user_config_path)
    module_yaml = Path(args.module_yaml)
    answers_path = Path(args.answers)

    # Validation BMad présent (managed config.toml doit avoir [core] avec output_folder)
    managed = load_toml_managed(config_path)
    core = managed.get("core") or {}
    if not core.get("output_folder") or not core.get("document_output_language"):
        sys.stderr.write(
            f"ERREUR : BMad pas configuré. {config_path} doit contenir [core] avec output_folder + document_output_language.\n"
            "Lancer /bmad-bmb-setup d'abord.\n"
        )
        sys.exit(1)

    # Module asset (reste YAML)
    module_def = load_yaml(module_yaml)
    module_code = module_def.get("code")
    if not module_code:
        sys.stderr.write("ERREUR : 'code' manquant dans module.yaml\n")
        sys.exit(1)

    variables = module_def.get("variables", {}) or {}

    if not answers_path.exists():
        sys.stderr.write(f"ERREUR : fichier answers introuvable : {answers_path}\n")
        sys.exit(1)
    with answers_path.open("r", encoding="utf-8") as f:
        answers = json.load(f)
    module_answers = answers.get("module", {}) or {}

    # Construction des deux dicts (custom team / custom user)
    team_values: dict = {
        "name": module_def.get("display_name") or module_def.get("name") or module_code,
        "description": module_def.get("description", ""),
        "version": module_def.get("version", "0.0.0"),
        "default_selected": bool(module_def.get("default_selected", False)),
    }
    user_values: dict = {}

    for var_name, var_def in variables.items():
        value = module_answers.get(var_name, var_def.get("default"))
        if var_def.get("user_setting", False):
            user_values[var_name] = value
        else:
            team_values[var_name] = value

    expected_team_keys = set(team_values.keys())
    expected_user_keys = set(user_values.keys())

    # Création dossier custom/ si absent
    custom_config_path.parent.mkdir(parents=True, exist_ok=True)

    # Merge custom/config.toml (team)
    team_doc = load_or_create_custom_doc(custom_config_path)
    upsert_egoas_table(team_doc, module_code, expected_team_keys, team_values)
    custom_config_path.write_text(tomlkit.dumps(team_doc), encoding="utf-8", newline="\n")
    print(f"[merge-config] {module_code} merge dans {custom_config_path}")

    # Merge custom/config.user.toml (personal) si user variables
    if user_values:
        user_doc = load_or_create_custom_doc(custom_user_config_path)
        upsert_egoas_table(user_doc, module_code, expected_user_keys, user_values)
        custom_user_config_path.write_text(tomlkit.dumps(user_doc), encoding="utf-8", newline="\n")
        print(f"[merge-config] variables user-setting merge dans {custom_user_config_path}")


if __name__ == "__main__":
    main()
