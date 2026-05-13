# zwd-module-egoas

Module Claude Code spécialisé domaine **EGOAS** (continuité du repo `egoas-module`) construit sur l'**architecture zwd-module** mémoire-optimisée — `egoas-agent-master` orchestrateur complexity-driven (1-5), agents wrappés sur BMad, agents domaine EGOAS (Sitia, Technicien Delphi), workflows portes directes, système mémoire partagée (`_zwd/memory/`), hooks runtime, override `CLAUDE.md` workspace.

> Repo en cours d'initialisation. Migration depuis `C:\dev\egoas-module` en cours via [/zwd-module-builder](.claude/skills/zwd-module-builder/SKILL.md). Voir [MIGRATION-PROMPT.md](MIGRATION-PROMPT.md).

## Origine

| Source | Rôle |
|---|---|
| [egoas-module](https://github.com/RomainM4/egoas-module) | Module legacy domaine EGOAS — fournit identité, agents Sitia / Technicien Delphi, conventions héritées |
| [zwd-module](https://github.com/RomainM4/zwd-module) | Module template architecture mémoire-optimisée — fournit pipeline A→B→C, conventions DEV-MEMORY-LAYOUT / FEATURE-PIPELINE / SKILL-A1 / HANDOFF-FORMAT, scripts build/validate/bump |

## État courant

- Squelette initialisé — pas encore de release.
- Skills domaine EGOAS portés depuis `egoas-module` : `egoas-agent-sitia`, `egoas-agent-technicien-delphi`.
- Skill mainteneur : `zwd-module-builder` (interne au repo, non distribué).
- Skills `egoas-*` génériques (master, dev, fix-bug, review, etc.) à générer par le pipeline `/zwd-module-builder`.

## Conventions

| Convention | Rôle |
|---|---|
| [SKILL-A1](design/conventions/SKILL-A1.md) | État pas évolution dans les SKILL.md |
| [HANDOFF-FORMAT](design/conventions/HANDOFF-FORMAT.md) | Squelette `features/<slug>/handoff.md` |
| [FEATURE-PIPELINE](design/conventions/FEATURE-PIPELINE.md) | Pipeline A→B→C |
| [DEV-MEMORY-LAYOUT](design/conventions/DEV-MEMORY-LAYOUT.md) | Meta-convention `design/` |

## Configuration BMad

Format **TOML uniquement** (`_bmad/config.toml`, `_bmad/config.user.toml`). Pas de YAML legacy.

## Prérequis

| Élément | Bloquant | Note |
|---|---|---|
| Module BMad installé dans le workspace | Oui | `/bmad-bmb-setup` doit avoir été exécuté |
| Agents BMad parents (`bmad-agent-{analyst,pm,architect,dev,tech-writer}`) installés | Oui | dans `<workspace>/.claude/skills/` |
| Python ≥ 3.11 | Oui | hooks + `merge-config.py` (`tomllib` stdlib) |
| Modules `tomlkit` + `PyYAML` | Oui | `python -m pip install tomlkit PyYAML` |
| `git` CLI | Recommandé | workflows VCS-aware |
| `pandoc` | Optionnel | bloque uniquement `/egoas-doc-to-md` |

## Maintenance

Voir [design/README.md](design/README.md) pour la reprise de contexte mainteneur, et [design/maintenance-guide.md](design/maintenance-guide.md) pour le cycle de release.
