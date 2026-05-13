# Changelog

Toutes les évolutions notables de `zwd-module-egoas` sont documentées ici. Format basé sur [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/), versionnement [SemVer](https://semver.org/lang/fr/).

## [Unreleased]

## [0.1.0] - 2026-05-13
### Added
- Squelette initial du repo `zwd-module-egoas` (design/conventions, scripts, _bmad/config.toml, dist/, .claude/skills).
- Skills domaine EGOAS portés depuis `egoas-module` : `egoas-agent-sitia`, `egoas-agent-technicien-delphi`.
- Skill mainteneur `zwd-module-builder` (interne, non distribué).
- Conventions héritées de `zwd-module` v0.3.0 : SKILL-A1, HANDOFF-FORMAT, FEATURE-PIPELINE, DEV-MEMORY-LAYOUT.

### Migration egoas-module → zwd-module-egoas (feature `migrate-egoas-to-zwd`)

Fork architectural combinant `zwd-module` v0.3.0 (template mémoire-optimisée) + `egoas-module` v2.6.0 (héritage domaine EGOAS validé 21 jours prod C:\Ego_SVN).

#### Infrastructure (T1)
- `module-manifest.yaml` SsoT complet : 20 skills distribués + 1 internal + 4 hooks + 9 config_variables + leak_check + zip_name_template `egoas-v{version}.zip`.
- `scripts/sync-from-manifest.py` rendu paramétrique sur `module.code` (egoas) + tolérant fichiers absents pendant construction initiale.
- Scripts PowerShell adaptés : `validate-module`, `build-zip`, `bump-version`, `deploy-local`. `install-builder-locally.sh` mise à jour références repo.
- `dist/install.md` + `dist/README.md` adaptés egoas (skills listing, /egoas-setup, anti-leak doc).

#### egoas-setup runtime + assets (T2)
- `egoas-setup` SKILL.md (435 L) : install + reconfigure module dans workspace, preflight Python 3.11 + tomlkit + PyYAML, runtime `_egoas/` (rétro-compat C:\Ego_SVN).
- `assets/CLAUDE.md` workspace override anti-leak natif Claude Code (validé incidents prod v2.4.3).
- `assets/egoas-context.md` (834 L) context partagé chargé par tous agents.
- `assets/docs/` × 7 templates (intake, case-brief, prd, architecture, final, integrations-modes, tracker-integration-pattern).
- `assets/hooks/` × 4 hooks runtime (svn-commit-guard, memory-tag-validate, memory-cure-reminder, restitution-lint) + lib partagée `egoas_hook_common.py`.
- `scripts/` × 6 (3 utilitaires bundle setup-logic + 3 runtime workspace EGOAS Delphi).

#### Agents (T3, T4, T5)
- `egoas-agent-sitia` (193 L) — refondue : fusion `zwd-agent-master` ⊕ identité Sitia legacy (D2). Complexity 1-5 + soft-gates + state.yaml + 6 agents nommés EGOAS (Marie/Jean/Victor/Amélie/Clara/Pauline) + restitution §R + context-budget split 80 %.
- 6 agents BMad-wrappés portés depuis zwd-agent-* avec injection nom EGOAS : Marie (analyste), Jean (pm), Victor (architecte), dev (sans alias), Clara (recetteur), Pauline (archiviste).
- `egoas-agent-technicien-delphi` (145 L) — Amélie promue depuis `.claude/skills/` vers `dist/skills/`. Identité métier conservée.

#### Memory cure + workflows (T6, T7)
- `egoas-memory-cure` (215 L) — base `zwd-memory-cure` (230 L condensée) + 3 injections P3 validées par compteurs prod : retrieval-misses (19 cumulés résolus), cross-curated relations bidirectionnelles (13 posées cure 05-13), staleness tracker. Skip ego-context promotion scoring (D5 — compteur 0 prod, report v0.2.0).
- 10 workflows portes directes batch : `egoas-{continue, dev, doc-to-md, document, fix-bug, help, refactor, review, roadmap, migrate-v12}`. Le port migrate-v12 reste direct (legacy EGOAS, pas d'équivalent zwd).

#### Design + handoff + release (T8)
- `design/foundation/initial-plan.md` documente l'origine fork (zwd + egoas) + 7 décisions cadres D1-D7.
- `design/decisions-journal.md` enrichi D1-D7 (runtime `_egoas/`, fusion sitia, skip compose, GO roadmap, base zwd memory-cure + injections P3, agent-dev + workflow coexistent, scope v0.1.0 MVH).
- `design/roadmap.md` Now/Next (v0.2.0)/Later/Parking lot/Hors scope.
- `design/maintenance-guide.md` procédures release, bump, diagnostic workspace cassé, smoke tests, rollback.
- `design/features/migrate-egoas-to-zwd/handoff.md` conforme HANDOFF-FORMAT 12 sections.

### Decisions cadres v0.1.0 (D1-D7)
- D1 Runtime `_egoas/` (rétro-compat workspace prod 21j)
- D2 Fusion master ⊕ sitia → `egoas-agent-sitia` unique (pas de skill master distinct)
- D3 `egoas-compose` SKIP v0.1.0 (compteur 0 multi-projet)
- D4 `egoas-roadmap` GO MVH (port direct zwd-roadmap)
- D5 `egoas-memory-cure` base zwd + 3 injections P3 ; skip ego-context scoring (compteur 0 v2.5)
- D6 `egoas-agent-dev` (BMad-wrappé) + `egoas-dev` (workflow) coexistent
- D7 Scope v0.1.0 = tout MVH en 8 tours ; v0.2.0 = compose + ego-context scoring + raffinements

### Hors scope v0.1.0 (report v0.2.0)
- `egoas-compose` (multi-projet)
- Ego-context promotion scoring 3-critères
- Refonte profonde workflows portes (tailoring EGOAS) — MVH v0.1.0 livre rebadged
- Hooks EGOAS au-delà des 4 zwd standards

[0.1.0]: https://github.com/RomainM4/zwd-module-egoas/releases/tag/v0.1.0
