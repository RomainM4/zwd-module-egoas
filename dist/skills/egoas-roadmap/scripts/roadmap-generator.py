#!/usr/bin/env python3
"""roadmap-generator.py — Helper /zwd-roadmap (synchronizer markers).

Génère ou synchronise un markdown agrégé des cas zwd actifs/archivés depuis les
state.yaml du workspace. Sections AUTO (entre `<!-- BEGIN AUTO: <id> -->` et
`<!-- END AUTO -->`) régénérées à chaque run ; le reste du fichier est préservé
octet-à-octet (vision long terme, runtime hardware, sub-Gantts macro, backlogs
projet — éditables librement).

Sections AUTO (IDs canoniques) :
    gantt-cas       — Mermaid Gantt simple cas zwd actifs/archivés
    cas-actifs      — Table cas actifs
    stories-detail  — Sous-section par cas avec stories_progress détaillé
    cas-archives    — Table archives
    backlog-zwd     — Extrait resume_hints + roadmap_extras.backlog

Modes :
    interactive (défaut)  — preview + prompt Y/N
    headless              — synchronise les zones AUTO sans prompt
    check-only            — exit 1 si drift sur zone AUTO, exit 0 sinon
    dry-run               — affiche le résultat sur stdout
    bootstrap             — génère skeleton initial si fichier absent

Usage:
    python roadmap-generator.py --workspace <abs-path>
                                [--output <rel-path>]
                                [--mode interactive|headless|check-only|dry-run|bootstrap]
                                [--no-timestamp]
"""

from __future__ import annotations

import argparse
import re
import sys
from datetime import datetime
from pathlib import Path

try:
    import yaml
except ImportError:
    print("ERREUR : PyYAML manquant. Installe avec : pip install pyyaml", file=sys.stderr)
    sys.exit(2)


CANONICAL_FIELDS = (
    "current_phase",
    "current_step",
    "complexity",
    "created",
    "last_updated",
    "stories_progress",
    "resume_hints",
    "last_agent",
)

# Dual-structure §1-bis : 00-pipeline/state.yaml (canonique niv ≥ 3) puis fallback racine slug.
ZWD_COURT_PATTERNS = (
    "_zwd/zwd-court/*/00-pipeline/state.yaml",
    "_zwd/zwd-court/*/state.yaml",
)
ARCHIVES_PATTERNS = (
    "_zwd/archives/*/*/00-pipeline/state.yaml",
    "_zwd/archives/*/*/state.yaml",
)

# Sections AUTO synchronisées par les markers HTML (ordre = ordre dans skeleton).
SECTIONS_AUTO_IDS = (
    "gantt-cas",
    "cas-actifs",
    "stories-detail",
    "cas-archives",
    "backlog-zwd",
)

# Markers HTML (regex DOTALL pour capturer les bodies multi-lignes).
MARKER_RE = re.compile(
    r"<!--\s*BEGIN AUTO:\s*(?P<id>[\w-]+)\s*-->\n"
    r"(?P<body>.*?)"
    r"<!--\s*END AUTO\s*-->",
    re.DOTALL,
)

# roadmap_extras fields dépréciés en v0.3.0 (vivent désormais en clair dans markdown manuel).
DEPRECATED_EXTRAS = ("vision", "runtime_state")
DEPRECATED_EXTRAS_PREFIX = "custom_"


# ============================================================================
# Discovery / parsing state.yaml
# ============================================================================

def _slug_from_state_path(path: Path) -> str:
    """Le slug est le dossier qui contient state.yaml (direct ou via 00-pipeline/)."""
    if path.parent.name == "00-pipeline":
        return path.parent.parent.name
    return path.parent.name


def discover_cases(workspace: Path, patterns: tuple[str, ...]) -> dict[str, Path]:
    """Retourne {slug: state_yaml_path}, priorité au premier pattern matché."""
    found: dict[str, Path] = {}
    for pattern in patterns:
        for path in sorted(workspace.glob(pattern)):
            slug = _slug_from_state_path(path)
            if slug not in found:
                found[slug] = path
    return found


def parse_state(path: Path) -> dict:
    """Parse un state.yaml et retourne dict canonique + roadmap_extras."""
    try:
        with path.open("r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
    except (yaml.YAMLError, OSError) as exc:
        print(f"WARN : YAML illisible {path} : {exc}", file=sys.stderr)
        data = {}

    if not isinstance(data, dict):
        data = {}

    result: dict = {"_path": str(path), "_slug": _slug_from_state_path(path)}

    for field in CANONICAL_FIELDS:
        result[field] = data.get(field)

    extras = data.get("roadmap_extras")
    result["roadmap_extras"] = extras if isinstance(extras, dict) else {}

    if not result["created"]:
        try:
            result["created"] = datetime.fromtimestamp(path.stat().st_mtime).date().isoformat()
        except OSError:
            result["created"] = ""

    return result


def sort_cases(cases: list[dict]) -> list[dict]:
    """Tri stable : created asc, slug asc."""
    return sorted(cases, key=lambda c: (str(c.get("created") or ""), c.get("_slug") or ""))


def warn_deprecated_extras(cases: list[dict]) -> None:
    """Émet un warning stderr unique par champ roadmap_extras déprécié rencontré."""
    seen: set[str] = set()
    for c in cases:
        extras = c.get("roadmap_extras", {})
        for key in extras.keys():
            is_deprecated = key in DEPRECATED_EXTRAS or key.startswith(DEPRECATED_EXTRAS_PREFIX)
            if is_deprecated and key not in seen:
                seen.add(key)
                print(
                    f"WARN : roadmap_extras.{key} déprécié depuis v0.3.0 (cas {c['_slug']}). "
                    "Vit désormais en clair dans le markdown manuel — voir CHANGELOG v0.3.0.",
                    file=sys.stderr,
                )


# ============================================================================
# Helpers de rendu
# ============================================================================

def _shorten_slug(slug: str) -> str:
    """YYYY-MM-DD_<descriptor> -> <descriptor> (max 28 chars Gantt)."""
    m = re.match(r"^\d{4}-\d{2}-\d{2}_(.+)$", slug)
    return (m.group(1) if m else slug)[:28]


def _stringify_date(value, fallback: str = "—") -> str:
    if not value:
        return fallback
    if isinstance(value, str):
        first = value.splitlines()[0] if "\n" in value else value
        return first.strip()[:30] or fallback
    return str(value)


def _format_stories_progress_summary(progress) -> str:
    """Format synthétique 'N/M done' pour la table cas-actifs."""
    if not progress:
        return "—"
    if isinstance(progress, dict):
        statuses = list(progress.values())
        done = sum(1 for s in statuses if s == "done")
        return f"{done}/{len(statuses)} done"
    if isinstance(progress, list):
        return f"{len(progress)} items"
    return str(progress)[:40]


# ============================================================================
# Render des sections AUTO (1 fonction par section, retourne body sans markers)
# ============================================================================

def render_section_gantt_cas(active: list[dict], archived: list[dict]) -> str:
    """Mermaid Gantt simple cas zwd actifs/archivés."""
    if not active and not archived:
        return "_(Aucun cas zwd détecté.)_\n"

    out = ["```mermaid", "gantt", "    title Cas zwd", "    dateFormat  YYYY-MM-DD",
           "    axisFormat  %m/%d", ""]

    def _gantt_lines(cases: list[dict], section_label: str, default_status: str) -> list[str]:
        lines = [f"    section {section_label}"]
        if not cases:
            lines.append("    (aucun)                     :milestone, none, 2026-01-01, 0d")
            return lines
        for c in cases:
            short = _shorten_slug(c["_slug"])
            start = _stringify_date(c.get("created"), "2026-01-01")
            end = _stringify_date(c.get("last_updated"), start)
            status = "done" if c.get("current_phase") == "done" else default_status
            lines.append(f"    {short:<28} :{status}, {c['_slug']}, {start}, {end}")
        return lines

    out += _gantt_lines(archived, "Cas archivés", "done")
    out.append("")
    out += _gantt_lines(active, "Cas actifs", "active")
    out.append("```")
    return "\n".join(out) + "\n"


def render_section_cas_actifs(active: list[dict]) -> str:
    """Table cas actifs."""
    if not active:
        return "_(Aucun cas actif.)_\n"

    lines = [
        "| Slug | Phase | Niv | Last updated | Stories | Last agent | Bloqueur |",
        "|---|---|---|---|---|---|---|",
    ]
    for c in active:
        blocker = c.get("roadmap_extras", {}).get("blocker") or "—"
        lines.append(
            f"| `{c['_slug']}` "
            f"| {c.get('current_phase') or '—'} "
            f"| {c.get('complexity') or '—'} "
            f"| {_stringify_date(c.get('last_updated'))} "
            f"| {_format_stories_progress_summary(c.get('stories_progress'))} "
            f"| {c.get('last_agent') or '—'} "
            f"| {blocker} |"
        )
    return "\n".join(lines) + "\n"


def render_section_stories_detail(active: list[dict]) -> str:
    """Sous-section par cas avec stories_progress détaillé (table Story | Status)."""
    cases_with_stories = [c for c in active if isinstance(c.get("stories_progress"), dict) and c["stories_progress"]]
    if not cases_with_stories:
        return "_(Aucun cas avec `stories_progress` détaillé. Cf. cas niv ≥ 4 uniquement.)_\n"

    blocks: list[str] = []
    for c in cases_with_stories:
        progress = c["stories_progress"]
        block = [f"### Stories — `{c['_slug']}`", "", "| Story | Status |", "|---|---|"]
        for story_id, status in progress.items():
            status_str = str(status) if status else "—"
            block.append(f"| `{story_id}` | {status_str} |")
        blocks.append("\n".join(block) + "\n")
    return "\n".join(blocks)


def render_section_cas_archives(archived: list[dict]) -> str:
    """Table cas archivés."""
    if not archived:
        return "_(Aucun cas archivé.)_\n"

    lines = [
        "| Slug | Closed date | Verdict | Note |",
        "|---|---|---|---|",
    ]
    for c in archived:
        verdict = c.get("current_phase") if c.get("current_phase") == "done" else "—"
        note = c.get("roadmap_extras", {}).get("archive_note") or "—"
        lines.append(
            f"| `{c['_slug']}` "
            f"| {_stringify_date(c.get('last_updated'))} "
            f"| {verdict} "
            f"| {note} |"
        )
    return "\n".join(lines) + "\n"


def render_section_backlog_zwd(active: list[dict]) -> str:
    """Backlog extrait resume_hints + roadmap_extras.backlog des cas actifs."""
    items: list[tuple[str, dict | str]] = []
    for c in active:
        extras_backlog = c.get("roadmap_extras", {}).get("backlog")
        if isinstance(extras_backlog, list) and extras_backlog:
            for it in extras_backlog:
                items.append((c["_slug"], it))
            continue
        rh = c.get("resume_hints") or {}
        next_agent = rh.get("next_agent") if isinstance(rh, dict) else None
        if next_agent:
            items.append((c["_slug"], {"item": f"Reprise par `{next_agent}`"}))

    if not items:
        return "_(Aucun backlog zwd extrait des state.yaml.)_\n"

    lines = [
        "| Slug | Item | Effort | Bloque |",
        "|---|---|---|---|",
    ]
    for slug, it in items:
        if isinstance(it, dict):
            item_text = str(it.get("item") or "—")
            effort = str(it.get("effort") or "—")
            blocks = str(it.get("blocks") or "—")
        else:
            item_text = str(it)
            effort = "—"
            blocks = "—"
        lines.append(f"| `{slug}` | {item_text} | {effort} | {blocks} |")
    return "\n".join(lines) + "\n"


def build_sections_dict(active: list[dict], archived: list[dict]) -> dict[str, str]:
    """Génère le dict {section_id: body} pour toutes les sections AUTO."""
    return {
        "gantt-cas": render_section_gantt_cas(active, archived),
        "cas-actifs": render_section_cas_actifs(active),
        "stories-detail": render_section_stories_detail(active),
        "cas-archives": render_section_cas_archives(archived),
        "backlog-zwd": render_section_backlog_zwd(active),
    }


# ============================================================================
# Markers parsing + splice
# ============================================================================

def has_markers(text: str) -> bool:
    """True si le texte contient au moins un marker BEGIN AUTO."""
    return MARKER_RE.search(text) is not None


def parse_existing_markers(text: str) -> dict[str, tuple[int, int]]:
    """Retourne {section_id: (body_start, body_end)} pour chaque marker trouvé."""
    found: dict[str, tuple[int, int]] = {}
    for match in MARKER_RE.finditer(text):
        section_id = match.group("id")
        body_start = match.start("body")
        body_end = match.end("body")
        found[section_id] = (body_start, body_end)
    return found


def splice_auto_sections(text: str, sections: dict[str, str]) -> str:
    """Régénère les bodies des markers AUTO depuis sections dict.

    Préserve byte-pour-byte le texte hors markers. Sections du dict sans marker
    correspondant dans le texte → warning stderr.
    """
    matches = list(MARKER_RE.finditer(text))
    if not matches:
        return text

    found_ids = {m.group("id") for m in matches}
    for sid in sections:
        if sid not in found_ids:
            print(
                f"WARN : section AUTO `{sid}` non insérée — marker absent du fichier. "
                "Lance `--bootstrap` pour ajouter les markers manquants.",
                file=sys.stderr,
            )

    # Reconstruction par splice from end (préserve indices).
    result = text
    for match in reversed(matches):
        section_id = match.group("id")
        if section_id not in sections:
            # Marker présent dans fichier mais inconnu côté helper : préservé tel quel.
            print(
                f"WARN : marker `BEGIN AUTO: {section_id}` inconnu — body préservé.",
                file=sys.stderr,
            )
            continue
        new_body = sections[section_id]
        if not new_body.endswith("\n"):
            new_body += "\n"
        result = result[: match.start("body")] + new_body + result[match.end("body"):]
    return result


# ============================================================================
# Bootstrap skeleton
# ============================================================================

def bootstrap_skeleton(sections: dict[str, str], no_timestamp: bool) -> str:
    """Génère le skeleton initial avec 5 markers AUTO peuplés + sections manuelles vides."""
    header = [
        "<!-- /zwd-roadmap synchronizer — sections AUTO entre BEGIN AUTO/END AUTO régénérées par /zwd-roadmap. -->",
        "<!-- Le reste du fichier est éditable librement et préservé à chaque run. -->",
    ]
    if not no_timestamp:
        header.append(f"<!-- last regenerated: {datetime.now().date().isoformat()} -->")
    header += ["", "# Roadmap projet", ""]

    def _auto_block(section_id: str, title: str, icon: str) -> list[str]:
        body = sections.get(section_id, "").rstrip("\n")
        return [
            f"## {icon} {title}",
            "",
            f"<!-- BEGIN AUTO: {section_id} -->",
            body,
            "<!-- END AUTO -->",
            "",
        ]

    body: list[str] = []
    body += _auto_block("gantt-cas", "Timeline cas zwd", "🗺️")
    body += _auto_block("cas-actifs", "Cas actifs", "🎯")
    body += _auto_block("stories-detail", "Stories détaillées", "📋")
    body += _auto_block("cas-archives", "Cas archivés", "📚")
    body += _auto_block("backlog-zwd", "Backlog zwd (extrait state.yaml)", "📦")

    body += [
        "---",
        "",
        "## 🔧 Runtime / Infrastructure",
        "",
        "<!-- Édite cette section librement — non écrasée par /zwd-roadmap. -->",
        "",
        "_(Décris ici l'état runtime du projet : hardware, services, versions...)_",
        "",
        "---",
        "",
        "## 🎯 Vision moyen terme",
        "",
        "<!-- Édite cette section librement. -->",
        "",
        "_(Décris ici les évolutions planifiées post-clôture des cas actuels.)_",
        "",
        "---",
        "",
        "## 🏢 Vision long terme",
        "",
        "<!-- Édite cette section librement. -->",
        "",
        "_(Décris ici la cap commerciale / multi-tenant / multi-année...)_",
        "",
        "---",
        "",
        "## 📦 Backlog projet (hors cas zwd)",
        "",
        "<!-- Édite cette section librement. -->",
        "",
        "_(Items de backlog projet-wide, indépendants des cas zwd actifs.)_",
        "",
    ]

    return "\n".join(header + body)


# ============================================================================
# Mode dispatch
# ============================================================================

def normalize(content: str) -> str:
    """Normalise pour comparaison byte-identical : LF + rstrip lignes."""
    return "\n".join(line.rstrip() for line in content.splitlines()) + "\n"


def write_or_compare(
    output_path: Path,
    sections: dict[str, str],
    mode: str,
    no_timestamp: bool,
) -> int:
    """Dispatch par mode. Retourne exit code."""

    if mode == "bootstrap":
        if not output_path.exists():
            content = normalize(bootstrap_skeleton(sections, no_timestamp))
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(content, encoding="utf-8", newline="\n")
            print(f"OK : {output_path} skeleton généré ({len(content)} octets).", file=sys.stderr)
            return 0

        existing = output_path.read_text(encoding="utf-8")
        if not has_markers(existing):
            print(
                f"REFUS : {output_path} existe sans markers AUTO. "
                "Backup recommandé puis rename, ensuite relance `--bootstrap`. "
                "Aucune modification effectuée.",
                file=sys.stderr,
            )
            return 1

        # Présent avec markers : régénère AUTO (idem headless).
        new_content = normalize(splice_auto_sections(existing, sections))
        output_path.write_text(new_content, encoding="utf-8", newline="\n")
        print(f"OK : {output_path} sections AUTO synchronisées.", file=sys.stderr)
        return 0

    if mode == "headless":
        if not output_path.exists():
            print(
                f"ERREUR : {output_path} absent. Lance `--bootstrap` d'abord.",
                file=sys.stderr,
            )
            return 1
        existing = output_path.read_text(encoding="utf-8")
        if not has_markers(existing):
            print(
                f"ERREUR : {output_path} sans markers AUTO. Lance `--bootstrap` d'abord.",
                file=sys.stderr,
            )
            return 1
        new_content = normalize(splice_auto_sections(existing, sections))
        output_path.write_text(new_content, encoding="utf-8", newline="\n")
        print(f"OK : {output_path} sections AUTO synchronisées.", file=sys.stderr)
        return 0

    if mode == "check-only":
        if not output_path.exists():
            print("DRIFT : roadmap.md absent. Lance `--bootstrap`.", file=sys.stderr)
            return 1
        existing = output_path.read_text(encoding="utf-8")
        if not has_markers(existing):
            print(
                "DRIFT : roadmap.md sans markers AUTO. Lance `--bootstrap`.",
                file=sys.stderr,
            )
            return 1
        new_content = normalize(splice_auto_sections(existing, sections))
        existing_normalized = normalize(existing)
        if new_content == existing_normalized:
            print("OK : pas de drift sur les zones AUTO.", file=sys.stderr)
            return 0
        print("DRIFT : zones AUTO divergent du regenerable.", file=sys.stderr)
        return 1

    if mode == "dry-run":
        if not output_path.exists():
            content = normalize(bootstrap_skeleton(sections, no_timestamp))
            sys.stdout.write(content)
            print("(dry-run : skeleton qui serait généré ; fichier absent)", file=sys.stderr)
            return 0
        existing = output_path.read_text(encoding="utf-8")
        if not has_markers(existing):
            content = normalize(bootstrap_skeleton(sections, no_timestamp))
            sys.stdout.write(content)
            print(
                "(dry-run : skeleton qui serait généré en `--bootstrap` ; fichier existant sans markers serait refusé)",
                file=sys.stderr,
            )
            return 0
        new_content = normalize(splice_auto_sections(existing, sections))
        sys.stdout.write(new_content)
        print("(dry-run : résultat de la synchronisation des zones AUTO)", file=sys.stderr)
        return 0

    if mode == "interactive":
        # Preview (idem dry-run sans message), puis l'opérateur (LLM-driven) doit prompt
        # Y/N et appeler --headless ou --bootstrap selon choix. Le helper Python ne
        # consomme pas stdin (Claude Code ne supporte pas input() interactif).
        if not output_path.exists():
            content = normalize(bootstrap_skeleton(sections, no_timestamp))
            sys.stdout.write(content)
            print(
                "(preview : skeleton qui serait généré par `--bootstrap`. "
                "Aucune écriture effectuée.)",
                file=sys.stderr,
            )
            return 0
        existing = output_path.read_text(encoding="utf-8")
        if not has_markers(existing):
            print(
                f"(preview : {output_path} existe sans markers AUTO. "
                "Mode `--bootstrap` refuserait. Backup + renommer requis.)",
                file=sys.stderr,
            )
            sys.stdout.write(existing)
            return 0
        new_content = normalize(splice_auto_sections(existing, sections))
        sys.stdout.write(new_content)
        print(
            "(preview : résultat de la synchronisation des zones AUTO. "
            "Aucune écriture effectuée. Pour appliquer : --headless.)",
            file=sys.stderr,
        )
        return 0

    print(f"ERREUR : mode inconnu {mode}", file=sys.stderr)
    return 2


# ============================================================================
# Main
# ============================================================================

def main() -> None:
    # Force UTF-8 sur stdout/stderr (Windows console = CP1252 par défaut, casse sur emojis).
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            try:
                stream.reconfigure(encoding="utf-8")
            except (AttributeError, OSError):
                pass

    parser = argparse.ArgumentParser(
        description="Synchronise les zones AUTO de _zwd/roadmap.md depuis state.yaml workspace."
    )
    parser.add_argument("--workspace", required=True, help="Path absolu du workspace (project-root).")
    parser.add_argument(
        "--output",
        default="_zwd/roadmap.md",
        help="Path relatif du fichier de sortie (défaut : _zwd/roadmap.md).",
    )
    parser.add_argument(
        "--mode",
        choices=("interactive", "headless", "check-only", "dry-run", "bootstrap"),
        default="interactive",
    )
    parser.add_argument(
        "--no-timestamp",
        action="store_true",
        help="Désactive le commentaire HTML 'last regenerated' (idempotence stricte cross-jour).",
    )
    args = parser.parse_args()

    workspace = Path(args.workspace).resolve()
    if not workspace.is_dir():
        print(f"ERREUR : workspace introuvable : {workspace}", file=sys.stderr)
        sys.exit(2)

    output_path = (workspace / args.output).resolve()

    active_paths = discover_cases(workspace, ZWD_COURT_PATTERNS)
    archived_paths = discover_cases(workspace, ARCHIVES_PATTERNS)

    active_data = sort_cases([parse_state(p) for p in active_paths.values()])
    archived_data = sort_cases([parse_state(p) for p in archived_paths.values()])

    warn_deprecated_extras(active_data + archived_data)

    sections = build_sections_dict(active_data, archived_data)
    rc = write_or_compare(output_path, sections, args.mode, args.no_timestamp)

    print(
        f"Cas actifs scannés : {len(active_data)} · Archivés : {len(archived_data)} · Mode : {args.mode}",
        file=sys.stderr,
    )
    sys.exit(rc)


if __name__ == "__main__":
    main()
