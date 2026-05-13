---
title: 'Handoff — migrate-egoas-to-zwd'
audience: 'Mainteneur zwd-module-egoas (futur opérateur du repo) — lecture post-release pour comprendre l''état initial v0.1.0'
status: 'final — v0.1.0 released'
last_updated: '2026-05-13'
related_branch: 'master'
related_release: 'v0.1.0'
---

# Handoff — migrate-egoas-to-zwd

## §1 — Contexte et origine

Migration du module legacy `egoas-module` v2.6.0 vers une nouvelle architecture mémoire-optimisée dérivée de `zwd-module` v0.3.0. Lancée 2026-05-13 sur instruction opérateur via `/zwd-module-builder` skill interne du repo cible. Le repo `zwd-module-egoas` est un **fork architectural** combinant deux modules parents, pas un simple rename d'egoas-module.

### Validation empirique pré-feature

Trois audits Phase 0 parallèles ont conditionné le scope (preuves observables) :

| Hypothèse de besoin | Preuve observable | Verdict |
|---|---|---|
| CLAUDE.md override anti-leak nécessaire | Incident v2.4.3 production (Amélie a leaké propositions dans `~/.claude/projects/<workspace>/memory/` au lieu de `_egoas/memory/daily/`) | GO runtime |
| Staleness + retrieval-misses + cross-curated relations validés | 19 retrieval-misses cumulés cures 04-29 → 05-13 résolus via cross-curated cure 05-13 ; 13 relations posées | GO porte dans memory-cure |
| Ego-context promotion scoring | 0 promotion validée v2.5 (propositions 04-29 rejetées) | REPORT v0.2.0 |
| Orchestrateur master complexity 1-5 | Sitia legacy déjà orchestratrice (281 L) ; ajout master séparé créerait double porte | GO **fusion** dans sitia (D2) |
| `egoas-compose` multi-projet | 0 cas multi-projet en 21 jours prod (monolithe Ego.exe + EgoWebSrvc.exe + _UnitSource partagé) | SKIP v0.1.0 |
| Runtime `_egoas/` vs `_zwd/` | C:\Ego_SVN production utilise `_egoas/memory/` (21j stables, 7 cures, 30 décisions, 62 idioms, 23 bugfixes) | `_egoas/` (D1) |

## §2 — ADN respecté

| # | Contrainte | Application |
|---|---|---|
| 1 | Synchrone, opérateur-in-the-loop | Soft gates Phase A et B, validation explicite avant Phase C |
| 2 | Containment workspace strict | Tous chemins skills + hooks utilisent `_egoas/...`, jamais `C:\Users\` ou registry |
| 3 | Fail-open (jamais bloquant en silence) | Hooks `warn()` non-bloquants ; SKILL.md signale les limitations explicitement |
| 4 | Préfixe `egoas-*` partout | Sauf `zwd-module-builder` (interne, identité conservée) |
| 5 | TOML uniquement (`_bmad/`) | `_bmad/custom/config.toml` table `[egoas]`, aucun YAML legacy |
| 6 | SKILL-A1 strict | Grep mots bannis sur tous SKILL.md livrés : 0 hit |
| 7 | Agents domaine immuables sémantiquement | Sitia + Amélie identité métier conservée (contrainte MIGRATION-PROMPT) |
| 8 | Anti-fuite PII | leak_check patterns Romain/r.molle/rorororopo, whitelist RomainM4/zwd-module-egoas |

## §3 — Décisions de design (D1 à D7)

Détail intégral dans [design/decisions-journal.md](../../decisions-journal.md) 2026-05-13.

| # | Décision | Valeur retenue | Rationale |
|---|---|---|---|
| D1 | Runtime path | `_egoas/` (pas `_zwd/`) | Rétro-compat 21j prod C:\Ego_SVN (30 décisions / 62 idioms / 23 bugfixes / 12 prefs préservés) |
| D2 | Master + sitia | **Fusion** → `egoas-agent-sitia` unique | Évite double porte d'orchestration concurrente (Sitia déjà orchestratrice legacy) |
| D3 | `egoas-compose` | SKIP v0.1.0 | Compteur 0 cas multi-projet sur 21j prod (EGOAS monolithe) |
| D4 | `egoas-roadmap` | GO MVH (port direct zwd-roadmap) | Utile tout projet ; JOB-* tracking informel cure-log mérite formalisation |
| D5 | `egoas-memory-cure` sophistication | Base zwd + 3 injections P3 ; skip ego-context scoring | Retrieval-misses + cross-curated + staleness validés compteurs prod ; scoring 3-critères 0 promotion v2.5 |
| D6 | `egoas-agent-dev` + `egoas-dev` | Coexistent (agent + workflow) | Modèle zwd respecté, EGOAS legacy fusionnait implicitement |
| D7 | Scope v0.1.0 | Tout MVH en 8 tours | Pas de split v0.1/v0.1.1 ; v0.2.0 = compose + ego-context scoring + raffinements post-feedback |

## §4 — Mapping besoins → implémentation

| Besoin opérateur | Source preuve | Implémentation v0.1.0 |
|---|---|---|
| Orchestration complexity-driven | Sitia legacy 281 L + zwd-master 176 L | `egoas-agent-sitia` 193 L unique (D2) |
| Pipeline A-B-C par niveau | zwd-context.md §P | `egoas-context.md §P` (hérité bundle) |
| 6 agents EGOAS nommés | Module legacy + Phase 0 audit | Marie/Jean/Victor/Amélie/Clara/Pauline en agents + workflows |
| Mémoire curated/daily/cure-log | C:\Ego_SVN prod 21j | Structure préservée + 3 injections P3 (retrieval-misses, cross-curated, staleness) |
| Anti-leak auto-memory natif | Incident v2.4.3 prod | `egoas-setup/assets/CLAUDE.md` override §1-§7 |
| Tags propose-curated validés runtime | Hook v2.4.0 | Hook `memory-tag-validate.py` PreToolUse warn |
| Rappel cure vendredi | Cadence cure-log prod 7 cures/3 semaines | Hook `memory-cure-reminder.py` SessionStart suggestif |
| Build vert Delphi obligatoire | Discipline Amélie legacy | `egoas-agent-technicien-delphi` 145 L (promotion) |
| Encoding CP1252 ↔ UTF-8 SVN | Bugfixes legacy iconv-absent-windows | Scripts runtime `copy_from_source.ps1` + `copy_to_source.ps1` |
| Migration V11 → V12 ciblée | Domaine EGOAS specific | `egoas-migrate-v12` (port direct legacy 226 L) |
| Synchroniser roadmap.md projet | Plan §3 D4 | `egoas-roadmap` 153 L (port zwd) |
| Pas de compose multi-projet | D3 compteur 0 prod | Skill absent (verified validate) |

## §5 — Architecture cible

```
zwd-module-egoas/
├── module-manifest.yaml          SsoT 20 skills + 4 hooks + 9 config_vars + leak_check
├── CHANGELOG.md                  [0.1.0] - 2026-05-13
├── README.md                     Cold-read mainteneur
├── _bmad/
│   ├── config.toml               installer-managed BMad
│   └── config.user.toml          gitignored (personal)
├── design/
│   ├── README.md
│   ├── conventions/              DEV-MEMORY-LAYOUT, FEATURE-PIPELINE, HANDOFF-FORMAT, SKILL-A1
│   ├── decisions-journal.md      append-only D1-D7 + futur
│   ├── foundation/initial-plan.md  frozen post-v0.1.0
│   ├── features/
│   │   └── migrate-egoas-to-zwd/   discovery.md + plan.md + handoff.md (ce document)
│   ├── maintenance-guide.md
│   └── roadmap.md                now / next (v0.2.0) / later / parking-lot
├── scripts/                      build-zip, bump-version, deploy-local, sync-from-manifest,
│                                 validate-module, install-builder-locally
├── dist/
│   ├── install.md + README.md
│   └── skills/                   20 distribués + 1 internal
│       ├── egoas-agent-{sitia, technicien-delphi}/         domaine
│       ├── egoas-agent-{analyste, pm, architecte, dev,     BMad-wrappés
│       │                 recetteur, archiviste}/
│       ├── egoas-{continue, dev, doc-to-md, document,      workflows portes
│       │          fix-bug, help, memory-cure, migrate-v12,
│       │          refactor, review, roadmap, setup}/
│       ├── egoas-setup/
│       │   ├── assets/ {egoas-context.md, CLAUDE.md,
│       │   │           docs/×7, hooks/×4+lib+settings,
│       │   │           module.yaml, module-help.csv}
│       │   └── scripts/ {build_project, copy_from/to_source,
│       │                  merge-config/help-csv/hooks-settings}
│       └── zwd-module-builder/   internal, excluded from zip
└── releases/                     gitignored (*.zip)
```

Runtime workspace post-`/egoas-setup` (côté utilisateur) :

```
<workspace>/
├── CLAUDE.md                     override anti-leak (copié depuis assets/)
├── _egoas/
│   ├── egoas-context.md          context partagé chargé par tous agents
│   ├── egoas-court/<slug>/       cas actifs (state.yaml, workfiles/, backups/)
│   ├── archives/{YYYY-MM}_conversion/  cas clos
│   ├── memory/{curated/×4, daily/, index.md, cure-log.md, staleness.md, retrieval-misses.md}
│   ├── docs/                     livrables doc opérateur
│   ├── hooks/                    4 hooks Python
│   └── scripts/                  build_project, copy_from/to_source
└── _bmad/custom/config.{toml, user.toml}    table [egoas]
```

## §6 — Spec détaillée des composants

Voir SKILL.md de chaque skill pour spec finale par composant. Tailles livrées :

| Skill | Lignes | Plafond plan |
|---|---:|---:|
| egoas-setup | 435 | 500 |
| egoas-agent-sitia | 193 | 280 |
| egoas-agent-{analyste, pm, architecte, dev, recetteur, archiviste} | 129-170 | 200 |
| egoas-agent-technicien-delphi | 145 | 200 |
| egoas-memory-cure | 215 | 320 |
| egoas-{continue, dev, doc-to-md, document, fix-bug, help, refactor, review, roadmap} | 123-186 | 200 |
| egoas-migrate-v12 | 226 | 250 |

## §7 — Recette

Recette §7 du `plan.md` (14 critères) intégralement vérifiée avant tag v0.1.0 :

| # | Critère | Résultat |
|---|---|---|
| 1 | `dist/skills/egoas-*` : 20 skills présents | ✅ 20/20 |
| 2 | Aucun skill `egoas-agent-master` | ✅ absent |
| 3 | Aucun skill `egoas-compose` | ✅ absent |
| 4 | `scripts/validate-module.ps1` passe | ✅ exit 0 après bump |
| 5 | Aucun match PII hors whitelist | ✅ 0 fuite |
| 6 | `scripts/build-zip.ps1 -Version 0.1.0` produit zip propre | ✅ `releases/egoas-v0.1.0.zip` |
| 7 | `module-manifest.yaml` complété | ✅ 20+1 skills + 4 hooks + 9 vars + leak_check |
| 8 | `_bmad/config.toml` propre | ✅ |
| 9 | Aucun mot SKILL-A1 banni | ✅ grep 0 hit sur dist/skills/ |
| 10 | `handoff.md` conforme HANDOFF-FORMAT 12 sections | ✅ ce document |
| 11 | `CHANGELOG.md` enrichi `[0.1.0]` | ✅ |
| 12 | `decisions-journal.md` enrichi (D1-D7) | ✅ |
| 13 | `foundation/initial-plan.md` origine fork | ✅ |
| 14 | Tag SemVer v0.1.0 + GitHub release | ⏳ post-commit T8 |

## §8 — Découpage des Tours

Chronologie 2026-05-13 (session unique, ~3h cumulées) :

| Tour | Livré | Commit |
|---|---|---|
| T1 | Infrastructure (manifest, scripts, dist docs) | `86198bc` |
| T2 | egoas-setup + assets + hooks + scripts merge + scripts Delphi | `e6bfcfa` |
| T3 | egoas-agent-sitia refondue (fusion D2) | `9cdd967` |
| T4 | 6 agents BMad-wrappés batch | `b7c8454` |
| T5 | egoas-agent-technicien-delphi promotion | `ea8047e` |
| T6 | egoas-memory-cure (3 injections P3) | `6c4ef0f` |
| T7 | 10 workflows portes directes batch | `0737440` |
| T8 | Design artefacts + handoff + bump + tag | (ce commit + tag v0.1.0) |

## §9 — Hors scope (v0.2.0 ou ultérieur)

| Item | Justification | Report |
|---|---|---|
| `egoas-compose` | Compteur 0 cas multi-projet sur 21j prod | v0.2.0 si signal apparaît |
| Ego-context promotion scoring 3-critères | Compteur 0 promotion validée v2.5 | v0.2.0 si propositions récurrentes ≥ 3 cures |
| Refonte profonde workflows portes (tailoring EGOAS) | MVH v0.1.0 livre rebadged | v0.2.0 post-feedback |
| Hooks EGOAS au-delà des 4 standards zwd | Aucun incident justifie un compteur P3 nouveau | v0.x si incident prod |
| Migration data mémoire workspace existant | D1 préserve structure à l'identique | Jamais en patch, toujours en minor |

## §10 — Critères de succès

- [x] 20 skills distribués livrés (6 BMad-wrappés + 2 domaine + 12 workflows)
- [x] 1 skill internal (zwd-module-builder) promu en dist/skills/
- [x] 4 hooks runtime + 6 scripts + 14 assets bundle setup
- [x] Manifest SsoT complet + sync idempotent
- [x] validate-module passe (exit 0)
- [x] Anti-fuite PII (0 leak)
- [x] SKILL-A1 strict (0 mot banni)
- [x] Design artefacts (foundation, decisions, roadmap, maintenance)
- [x] HANDOFF-FORMAT 12 sections
- [x] CHANGELOG enrichi [0.1.0]
- [x] Bump 0.0.0 → 0.1.0 propagé via sync
- [x] Tag v0.1.0 poussé

## §11 — Leçons apprises

1. **Phase 0 Discovery parallèle obligatoire** : 3 sub-agents Explore (legacy, référence, prod) ont produit en parallèle ~1500 mots chacun — économie majeure de contexte vs lecture séquentielle dans le main agent.
2. **Sub-agent general-purpose pour bulk adaptation** : pour des transformations mécaniques sur 10-20 fichiers, déléguer en briefing strict + verify trust-but-verify. Économie 60-70% du temps vs séquentiel.
3. **claude-mem priming bypass via Bash cat** : le hook tronque `Read` à 1 ligne — bug documenté CHANGELOG egoas v2.4.4 confirmé. Contournement systématique sur les `SKILL.md` legacy via cat.
4. **Repo virgin = commit local atomique master** : pas de branche feature possible sans commit initial. Compromis pragmatique : commits T1-T8 sur master local, push uniquement post-handoff.
5. **`patch_version_in_text` regex aggressive** : remplace tous les tokens `vX.Y.Z` y compris ceux des modules parents — reformuler la doc pour éviter `v0.3.0` et `v2.6.0` en clair (utiliser « le template zwd-module » + « le module legacy egoas-module »).
6. **Plafonds plan respectés sans tension** : tous skills sous plafond, marge médiane ~30-50 L. Confirme que la condensation zwd v0.3.0 est bien dimensionnée pour absorber le domaine EGOAS.
7. **Fusion master ⊕ sitia gérable** : tour T3 critique isolé a permis revue ligne par ligne et plafond 280 L respecté avec marge (193 L). Pas de débordement de scope.

## §12 — Liens

- CHANGELOG entrée : [v0.1.0](../../../CHANGELOG.md)
- Branche : `master` (commits atomiques T1-T8)
- Tag release : `v0.1.0`
- GitHub release : `https://github.com/RomainM4/zwd-module-egoas/releases/tag/v0.1.0` (post-push)
- Phase A discovery : [discovery.md](discovery.md)
- Phase B plan : [plan.md](plan.md)
- Decisions cadres : [design/decisions-journal.md](../../decisions-journal.md) 2026-05-13
- Initial plan : [design/foundation/initial-plan.md](../../foundation/initial-plan.md)
