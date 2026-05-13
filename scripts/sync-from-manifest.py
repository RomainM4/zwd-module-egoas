#!/usr/bin/env python3
"""
sync-from-manifest.py — Single Source of Truth propagator.

Lit `module-manifest.yaml` (racine du repo) et régénère les fichiers dérivés :
  - dist/skills/{code}-setup/assets/module.yaml             (regen complet)
  - dist/skills/{code}-setup/assets/module-help.csv         (regen complet)
  - dist/skills/{code}-setup/assets/hooks/settings.template.json (regen complet)
  - dist/skills/{code}-setup/assets/{code}-context.md       (patch frontmatter version, si fichier présent)
  - dist/install.md                                         (patch tokens version, si fichier présent)
  - dist/README.md                                          (patch tokens version, si fichier présent)
  - scripts/validate-module.ps1                             (patch BEGIN/END markers)
  - scripts/build-zip.ps1                                   (patch BEGIN/END markers)
  - scripts/deploy-local.ps1                                (patch BEGIN/END markers)

Le préfixe `{code}` est lu depuis `module.code` du manifest. Pour zwd-module-egoas, `code = egoas`.

Usage :
    python scripts/sync-from-manifest.py             # applique les changements
    python scripts/sync-from-manifest.py --check-only # exit 1 si drift détecté (no write)

Idempotent : si le manifest reflète déjà l'état des fichiers dérivés, aucun fichier
n'est modifié. Les fichiers absents sont skipés gracieusement (utile pendant la
construction initiale du module où les assets setup ne sont pas encore livrés).
"""

import argparse
import csv
import io
import json
import re
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.stderr.write("ERREUR : module PyYAML requis. Installer avec : pip install PyYAML\n")
    sys.exit(2)


REPO_ROOT = Path(__file__).resolve().parent.parent
MANIFEST_PATH = REPO_ROOT / "module-manifest.yaml"

CSV_HEADER = [
    "module", "skill", "display-name", "menu-code", "description", "action",
    "args", "phase", "after", "before", "required", "output-location", "outputs",
]

GENERATED_BLOCK_RE = re.compile(
    r"^(?P<prefix>[ \t]*)# === BEGIN GENERATED FROM module-manifest\.yaml — DO NOT EDIT ===.*?# === END GENERATED ===",
    re.MULTILINE | re.DOTALL,
)

BEGIN_MARKER = "# === BEGIN GENERATED FROM module-manifest.yaml — DO NOT EDIT ==="
END_MARKER = "# === END GENERATED ==="


def load_manifest() -> dict:
    if not MANIFEST_PATH.exists():
        sys.stderr.write(f"ERREUR : {MANIFEST_PATH} introuvable.\n")
        sys.exit(2)
    with MANIFEST_PATH.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    if data.get("schema_version") != 1:
        sys.stderr.write(f"ERREUR : schema_version {data.get('schema_version')} non supporté (attendu : 1).\n")
        sys.exit(2)
    return data


def render_module_yaml(manifest: dict) -> str:
    """Régénère dist/skills/{code}-setup/assets/module.yaml."""
    mod = manifest["module"]
    lines = [
        f"name: {mod['code']}",
        f"code: {mod['code']}",
        f'display_name: "{mod["display_name"]}"',
        f'version: "{mod["version"]}"',
        f'description: "{mod["description"]}"',
        f"default_selected: {str(mod['default_selected']).lower()}",
        "",
        "variables:",
    ]
    for var in manifest["config_variables"]:
        lines.append(f"  {var['name']}:")
        lines.append(f'    prompt: "{var["prompt"]}"')
        default = var["default"]
        if isinstance(default, str):
            lines.append(f'    default: "{default}"')
        else:
            lines.append(f"    default: {default}")
        if "values" in var:
            values_str = ", ".join(f'"{v}"' for v in var["values"])
            lines.append(f"    values: [{values_str}]")
        lines.append(f"    user_setting: {str(var['user_setting']).lower()}")
    return "\n".join(lines) + "\n"


def render_module_help_csv(manifest: dict) -> str:
    """Régénère dist/skills/{code}-setup/assets/module-help.csv."""
    buf = io.StringIO(newline="")
    writer = csv.writer(buf, quoting=csv.QUOTE_MINIMAL, lineterminator="\n")
    writer.writerow(CSV_HEADER)
    for wf in manifest["skills"]["workflows"]:
        writer.writerow([
            manifest["module"]["code"],
            wf["code"],
            wf["display_name"],
            wf["menu"],
            wf["description"],
            wf["action"],
            wf.get("args", ""),
            "",  # phase
            "",  # after
            "",  # before
            "",  # required
            wf.get("output_location", ""),
            wf.get("outputs", ""),
        ])
    return buf.getvalue()


def render_settings_template_json(manifest: dict) -> str:
    """Régénère dist/skills/{code}-setup/assets/hooks/settings.template.json."""
    code = manifest["module"]["code"]
    by_event: dict[str, list[dict]] = {}
    for hook in manifest["hooks"]:
        event = hook["event"]
        cmd = (
            '{python} "$CLAUDE_PROJECT_DIR/_'
            + code
            + '/hooks/'
            + hook["script_relpath"]
            + '"'
        )
        entry = {
            "matcher": hook["matcher"],
            "hooks": [{"type": "command", "command": cmd}],
        }
        by_event.setdefault(event, []).append(entry)

    settings = {"hooks": by_event}
    return json.dumps(settings, indent=2, ensure_ascii=False) + "\n"


def render_powershell_block(content: str) -> str:
    """Wrap content with BEGIN/END markers."""
    return f"{BEGIN_MARKER}\n{content.rstrip()}\n{END_MARKER}"


def render_validate_skills_block(manifest: dict) -> str:
    skills = [s["code"] for s in manifest["skills"]["agents"]] + [
        s["code"] for s in manifest["skills"]["workflows"]
    ]
    internal = manifest["skills"]["internal"]
    lines = ["$expectedSkills = @("]
    for code in skills:
        lines.append(f'    "{code}",')
    lines[-1] = lines[-1].rstrip(",")
    lines.append(")")
    lines.append("$internalOnlySkills = @(")
    for code in internal:
        lines.append(f'    "{code}",')
    lines[-1] = lines[-1].rstrip(",")
    lines.append(")")
    return render_powershell_block("\n".join(lines))


def render_validate_leaks_block(manifest: dict) -> str:
    patterns = manifest["leak_check"]["patterns"]
    whitelist = manifest["leak_check"]["whitelist"]
    lines = ["$patterns = @("]
    for p in patterns:
        lines.append(f'    "{p}",')
    lines[-1] = lines[-1].rstrip(",")
    lines.append(")")
    lines.append("$whitelist = @(")
    for w in whitelist:
        lines.append(f'    "{w}",')
    lines[-1] = lines[-1].rstrip(",")
    lines.append(")")
    return render_powershell_block("\n".join(lines))


def render_buildzip_internal_block(manifest: dict) -> str:
    internal = manifest["skills"]["internal"]
    lines = ["$internalOnlySkills = @("]
    for code in internal:
        lines.append(f'    "{code}",')
    lines[-1] = lines[-1].rstrip(",")
    lines.append(")")
    return render_powershell_block("\n".join(lines))


def render_deploylocal_internal_block(manifest: dict) -> str:
    return render_buildzip_internal_block(manifest)


def patch_powershell_blocks(file_path: Path, blocks_in_order: list[str]) -> str:
    """Replace consecutive BEGIN/END blocks in file_path with the supplied blocks."""
    if not file_path.exists():
        sys.stderr.write(f"ERREUR : {file_path} introuvable\n")
        sys.exit(2)
    text = file_path.read_text(encoding="utf-8")
    matches = list(GENERATED_BLOCK_RE.finditer(text))
    if len(matches) != len(blocks_in_order):
        sys.stderr.write(
            f"ERREUR : {file_path} a {len(matches)} bloc(s) BEGIN/END mais le manifest "
            f"en attend {len(blocks_in_order)}\n"
        )
        sys.exit(2)
    # Replace from the end to preserve indices.
    for match, new_block in zip(reversed(matches), reversed(blocks_in_order)):
        text = text[: match.start()] + new_block + text[match.end() :]
    return text


def patch_module_context_frontmatter(file_path: Path, version: str) -> str | None:
    """Update `version: '...'` in {code}-context.md frontmatter. Returns None if absent."""
    if not file_path.exists():
        return None
    text = file_path.read_text(encoding="utf-8")
    new = re.sub(
        r"(?m)^version:\s*['\"][^'\"]+['\"]",
        f"version: '{version}'",
        text,
        count=1,
    )
    return new


def patch_version_in_text(text: str, version: str) -> str:
    """Generic regex patches for `vX.Y.Z` and `Version : X.Y.Z` tokens."""
    text = re.sub(
        r"(?<![\w\d])v\d+\.\d+\.\d+(?![\w\d])",
        f"v{version}",
        text,
    )
    text = re.sub(
        r"(?i)Version\s*:\s*\d+\.\d+\.\d+",
        f"Version : {version}",
        text,
    )
    text = re.sub(
        r"(?i)release\s+v\d+\.\d+\.\d+",
        f"release v{version}",
        text,
    )
    return text


def build_renders(manifest: dict) -> list[tuple[Path, str]]:
    """Returns list of (file_path, new_content). Skips files with new_content=None."""
    version = manifest["module"]["version"]
    code = manifest["module"]["code"]
    setup_assets = f"dist/skills/{code}-setup/assets"
    out: list[tuple[Path, str]] = []

    # Full regeneration (always created or overwritten)
    out.append((
        REPO_ROOT / f"{setup_assets}/module.yaml",
        render_module_yaml(manifest),
    ))
    out.append((
        REPO_ROOT / f"{setup_assets}/module-help.csv",
        render_module_help_csv(manifest),
    ))
    out.append((
        REPO_ROOT / f"{setup_assets}/hooks/settings.template.json",
        render_settings_template_json(manifest),
    ))

    # PowerShell BEGIN/END markers (file must exist)
    validate_path = REPO_ROOT / "scripts/validate-module.ps1"
    out.append((
        validate_path,
        patch_powershell_blocks(validate_path, [
            render_validate_skills_block(manifest),
            render_validate_leaks_block(manifest),
        ]),
    ))

    buildzip_path = REPO_ROOT / "scripts/build-zip.ps1"
    out.append((
        buildzip_path,
        patch_powershell_blocks(buildzip_path, [
            render_buildzip_internal_block(manifest),
            render_validate_leaks_block(manifest),
        ]),
    ))

    deploylocal_path = REPO_ROOT / "scripts/deploy-local.ps1"
    out.append((
        deploylocal_path,
        patch_powershell_blocks(deploylocal_path, [
            render_deploylocal_internal_block(manifest),
        ]),
    ))

    # Patches version-only — skip si fichier absent (utile pendant build initial)
    module_context_path = REPO_ROOT / f"{setup_assets}/{code}-context.md"
    patched = patch_module_context_frontmatter(module_context_path, version)
    if patched is not None:
        out.append((module_context_path, patched))

    install_path = REPO_ROOT / "dist/install.md"
    if install_path.exists():
        out.append((
            install_path,
            patch_version_in_text(install_path.read_text(encoding="utf-8"), version),
        ))

    readme_path = REPO_ROOT / "dist/README.md"
    if readme_path.exists():
        out.append((
            readme_path,
            patch_version_in_text(readme_path.read_text(encoding="utf-8"), version),
        ))

    return out


def main():
    parser = argparse.ArgumentParser(description="Sync from module-manifest.yaml")
    parser.add_argument(
        "--check-only",
        action="store_true",
        help="Exit 1 if drift detected, no write.",
    )
    args = parser.parse_args()

    manifest = load_manifest()
    renders = build_renders(manifest)

    drift = []
    for path, new_content in renders:
        old_content = path.read_text(encoding="utf-8") if path.exists() else ""
        if old_content != new_content:
            drift.append(path)

    if args.check_only:
        if drift:
            print(f"DRIFT detecté sur {len(drift)} fichier(s) :")
            for p in drift:
                print(f"  - {p.relative_to(REPO_ROOT)}")
            sys.exit(1)
        print("Aucun drift -- manifest et fichiers dérivés synchronisés.")
        sys.exit(0)

    # Apply.
    if not drift:
        print("Aucun changement -- déjà synchronisés.")
        return

    for path, new_content in renders:
        if path.exists() and path.read_text(encoding="utf-8") == new_content:
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(new_content, encoding="utf-8", newline="\n")
        print(f"  [SYNC] {path.relative_to(REPO_ROOT)}")
    print(f"Sync OK -- {len(drift)} fichier(s) mis à jour.")


if __name__ == "__main__":
    main()
