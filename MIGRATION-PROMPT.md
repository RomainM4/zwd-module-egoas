# Prompt de migration `egoas-module` → `zwd-module-egoas`

**Document à donner au skill `/zwd-module-builder`** une fois Claude Code ouvert dans `c:\dev\zwd-module-egoas`.

> Le skill `/zwd-module-builder` est interne au repo et impose Phase 0 Discovery + pipeline A→B→C + P1/P2/P3. Cette migration est traitée comme **une feature multi-tours** (slug suggéré : `migrate-egoas-to-zwd`).

---

## Prompt à coller dans Claude Code

```
/zwd-module-builder

Demande : migration complète du module legacy `egoas-module` (C:\dev\egoas-module) vers la nouvelle architecture mémoire-optimisée de ce repo `zwd-module-egoas` (fork architectural de zwd-module v0.3.0). Préfixe skills cible : `egoas-*` (conservé). Slug feature : `migrate-egoas-to-zwd`.

## Contexte

Le repo `zwd-module-egoas` vient d'être créé (squelette nu : design/conventions + scripts + _bmad/config.toml + dist templates + 3 skills déjà portés en .claude/skills/ : egoas-agent-sitia, egoas-agent-technicien-delphi, zwd-module-builder). Il doit accueillir les 17 skills génériques (analyste, architecte, archiviste, pm, recetteur, continue, dev, doc-to-md, document, fix-bug, help, memory-cure, migrate-v12, module-builder, refactor, review, setup) en les portant depuis `egoas-module` ET en les alignant sur l'architecture zwd.

L'objectif n'est PAS un simple copier-coller renommé. C'est une **refonte structurelle** qui doit absorber les améliorations livrées dans `zwd-module` depuis le fork (notamment l'optimisation mémoire `_zwd/memory/` curated/daily/cure-log + le pipeline FEATURE-PIPELINE A→B→C + l'architecture orchestrateur master).

## Sources de vérité à auditer (Phase 0 Discovery)

0. **Workspace production utilisant egoas-module**:
`C:\Ego_SVN` (plus d'un mois d'utilisation de egoas-module pour le développement du logiciel EGO)
1. **Source legacy** : `C:\dev\egoas-module\dist\skills\egoas-*` (19 skills + leurs SKILL.md)
2. **Source legacy contexte** : `C:\dev\egoas-module\design\` (conventions, branches, tours, decisions-journal, module-plan)
3. **Source legacy historique** : `C:\dev\egoas-module\CHANGELOG.md` (trajectoire et état v-cible)
4. **Référence architecture cible** : `C:\dev\zwd-module\dist\skills\zwd-*` (20 skills, dont zwd-agent-master, zwd-compose, zwd-roadmap qui n'existent pas en egoas)
5. **Référence architecture cible** : `C:\dev\zwd-module\design\` (FEATURE-PIPELINE, DEV-MEMORY-LAYOUT, foundation/initial-plan.md, features/*/handoff.md)
6. **Référence manifest cible** : `C:\dev\zwd-module\module-manifest.yaml` (structure SSoT à reproduire)
7. **Repo cible déjà initialisé** : `C:\dev\zwd-module-egoas\` (squelette présent, manifest stub à compléter, skills à générer dans dist/skills/)

## Différences à arbitrer

| Sujet | egoas-module | zwd-module | Décision attendue Phase A |
|---|---|---|---|
| Orchestrateur principal | absent (pas de `egoas-agent-master`) | `zwd-agent-master` complexity-driven 1-5 | Introduire `egoas-agent-master` (port depuis zwd-agent-master) ? |
| Workflow composition multi-projets | absent (pas de `egoas-compose`) | `zwd-compose` | À porter ou skip ? (domaine EGOAS = monolithe ?) |
| Workflow roadmap synchronizer | absent (pas de `egoas-roadmap`) | `zwd-roadmap` (v0.3.0 markers HTML) | À porter — projet de toute taille en bénéficie |
| `*-dev` | workflow porte directe | agent BMad-wrappé `zwd-agent-dev` + workflow `zwd-dev` | Clarifier : porter les deux comme zwd ? |
| `*-memory-cure` | présent legacy | présent + curated/daily/cure-log optimisé | Aligner sur zwd (gain mémoire visé par cette migration) |
| `*-setup` | présent (provisionne `_egoas/`) | présent (provisionne `_zwd/`) + override CLAUDE.md anti-leak | Aligner sur zwd, runtime renommé `_egoas/` ou `_zwd/` (à trancher) |
| `*-migrate-v12` | spécifique EGOAS | absent | Conserver tel quel (domaine) |
| `*-module-builder` | présent dans dist/skills (legacy interne) | présent comme skill INTERNE non distribué | Aligner sur zwd : non distribué, déjà porté en `.claude/skills/zwd-module-builder/` |
| Agents domaine | sitia, technicien-delphi | aucun | Déjà portés en `.claude/skills/` — promouvoir vers `dist/skills/` après validation |
| Config BMad | TOML + YAML legacy | TOML uniquement (drop YAML v0.2.2) | TOML uniquement (déjà décidé) |
| Conventions design | SKILL-A1, handoff-format (2 fichiers) | + FEATURE-PIPELINE, DEV-MEMORY-LAYOUT (5 fichiers) | Hériter de zwd (déjà copié) |
| Foundation + features pipeline | absent | présent A→B→C | Hériter de zwd (squelette déjà copié) |

## Contraintes non-négociables

1. **Préfixe skills** : `egoas-*` partout (sauf `zwd-module-builder` interne, déjà nommé).
2. **TOML uniquement** : aucun YAML legacy dans `_bmad/`. La config skill module.yaml peut rester YAML (BMad convention) mais le projet config est TOML.
3. **SKILL-A1 stricte** : tous les SKILL.md générés doivent être en état présent — pas de "désormais", pas de "ne…plus", pas de "migré vers".
4. **HANDOFF-FORMAT** : la feature `migrate-egoas-to-zwd` doit produire un `design/features/migrate-egoas-to-zwd/handoff.md` final conforme.
5. **Anti-fuite** : `validate-module.ps1` ne doit pas signaler de PII dans `dist/skills/`.
6. **Agents domaine** : Sitia et Technicien Delphi sont **immuables sémantiquement** (identité métier, prompt système non altéré). Seules les références au runtime (`_egoas/` → `_zwd/` ou rebranding) peuvent évoluer.

## Phase 0 Discovery — Inputs spécifiques à cette migration

Au-delà des 7 étapes Phase 0 standard, ajouter :

8. Lire `C:\dev\egoas-module\dist\skills\egoas-memory-cure\SKILL.md` ET `C:\dev\zwd-module\dist\skills\zwd-memory-cure\SKILL.md` côte à côte → produire un diff sémantique (qu'est-ce que zwd fait de mieux ? quels compteurs P3 ont justifié ces évolutions ?).
9. Lire `C:\dev\egoas-module\CHANGELOG.md` (toutes versions) → repérer les **leçons apprises** non encore propagées dans zwd-module — elles doivent revenir dans la nouvelle version egoas.
10. Lire `C:\dev\egoas-module\design\branches\*\` et `C:\dev\egoas-module\design\tours\*\` → archéologie des chantiers passés, à fusionner dans `design/foundation/` ou `design/features/` du nouveau repo.
11. Si `egoas-module/_bmad/config.toml` contient des `[modules.bmm/cis]` variables non encore présentes dans `zwd-module-egoas/_bmad/config.toml` → les reporter.

## Livrables attendus (Phase C)

À l'issue du pipeline, le repo `zwd-module-egoas` contient :

- `dist/skills/egoas-*` : les 17 skills génériques portés + promus depuis `.claude/skills/` les 2 skills domaine (sitia, technicien-delphi).
- `module-manifest.yaml` complété avec liste skills + hooks + config_variables alignés.
- `design/foundation/initial-plan.md` documentant l'origine fork zwd + héritage egoas.
- `design/features/migrate-egoas-to-zwd/{discovery.md, plan.md, handoff.md}`.
- `design/decisions-journal.md` enrichi avec les décisions structurelles arbitrées (orchestrateur, compose, runtime naming, etc.).
- `CHANGELOG.md` avec section `[0.1.0]` initiale documentant la livraison migration.
- `scripts/validate-module.ps1` passe vert.
- Build `scripts/build-zip.ps1 -Version 0.1.0` produit `releases/egoas-v0.1.0.zip` propre.

## Application des principes

- **P1 — Curiosité active** : pour chaque skill porté, situer dans le workflow opérateur EGOAS réel (qui invoque, pour quel besoin métier). Si pas de réponse → re-audit egoas-module dist/CHANGELOG.
- **P2 — Refactor avant création** : pour chaque skill, comparer egoas vs zwd avant de coder le nouveau ; quand zwd contient déjà la logique mémoire-optimisée, **partir du zwd et y injecter le domaine** plutôt que de partir d'egoas et reimplémenter le pipeline mémoire.
- **P3 — Validation empirique** : toute règle/hook/variable ajoutée doit citer un compteur d'incidents observable dans le CHANGELOG egoas OU le cure-log zwd. Pas de compteur → règle déclarative seulement.

## Soft gates opérateur

- Après Phase 0 → validation reformulation (« j'ai compris ça : … »).
- Après Phase B → validation scope MVH (quelle release SemVer, quels skills dans v0.1.0 vs reportés v0.2.0).
- Avant Phase C tour final → review architecture (orchestrateur master oui/non, compose oui/non).
- Post-merge → validation handoff final + tag.

## Mode de travail

- Pas de commit/push pendant Phase A et B (artefacts design seulement).
- Phase C : commits atomiques par skill porté ou par tranche cohérente (ex : « port agents BMad-wrappés », « port workflow memory-cure aligné zwd », etc.).
- Tag SemVer en fin de pipeline, pas avant.
```

---

## Annexe — Inventaire skills à porter

**Depuis `egoas-module/dist/skills/` (19 → 17 génériques à porter + 2 déjà portés)** :

| # | Skill source | Cible attendue | Stratégie |
|---|---|---|---|
| 1 | egoas-agent-analyste | egoas-agent-analyste | Port depuis zwd-agent-analyste + inject domaine EGOAS |
| 2 | egoas-agent-architecte | egoas-agent-architecte | Idem zwd-agent-architecte |
| 3 | egoas-agent-archiviste | egoas-agent-archiviste | Idem zwd-agent-archiviste |
| 4 | egoas-agent-pm | egoas-agent-pm | Idem zwd-agent-pm |
| 5 | egoas-agent-recetteur | egoas-agent-recetteur | Idem zwd-agent-recetteur |
| 6 | egoas-agent-sitia | egoas-agent-sitia | **Déjà porté** en `.claude/skills/` — promouvoir vers `dist/skills/` après validation |
| 7 | egoas-agent-technicien-delphi | egoas-agent-technicien-delphi | **Déjà porté** en `.claude/skills/` — promouvoir vers `dist/skills/` après validation |
| 8 | egoas-continue | egoas-continue | Port depuis zwd-continue |
| 9 | egoas-dev | egoas-dev | Port depuis zwd-dev (workflow) — clarifier rapport à `egoas-agent-dev` à créer |
| 10 | egoas-doc-to-md | egoas-doc-to-md | Port depuis zwd-doc-to-md |
| 11 | egoas-document | egoas-document | Port depuis zwd-document |
| 12 | egoas-fix-bug | egoas-fix-bug | Port depuis zwd-fix-bug |
| 13 | egoas-help | egoas-help | Port depuis zwd-help |
| 14 | egoas-memory-cure | egoas-memory-cure | **Critique** — partir de zwd-memory-cure (optimisé), injecter spécificités egoas si compteur P3 |
| 15 | egoas-migrate-v12 | egoas-migrate-v12 | Port direct depuis egoas-module (domaine spécifique, pas d'équivalent zwd) |
| 16 | egoas-module-builder | (skip — utiliser `zwd-module-builder` déjà porté) | À ne pas distribuer dans dist/skills/ — outil interne |
| 17 | egoas-refactor | egoas-refactor | Port depuis zwd-refactor |
| 18 | egoas-review | egoas-review | Port depuis zwd-review |
| 19 | egoas-setup | egoas-setup | **Critique** — partir de zwd-setup, adapter runtime path (`_zwd/` ou `_egoas/` à trancher) |

**À introduire (présents en zwd, absents en egoas — décision Phase A)** :

| Skill | Stratégie suggérée |
|-------|-------------------|
| egoas-agent-master | Port depuis zwd-agent-master (orchestrateur 1-5) — fort gain UX opérateur |
| egoas-agent-dev | Port depuis zwd-agent-dev (BMad-wrappé) — distinct du workflow `egoas-dev` |
| egoas-compose | Optionnel — pertinent uniquement si EGOAS compose plusieurs projets |
| egoas-roadmap | Recommandé — synchronizer markers HTML, utile tout projet |

---

## Notes d'invocation

- Ouvrir Claude Code dans `c:\dev\zwd-module-egoas` (pas zwd-module).
- Le skill `/zwd-module-builder` y est déjà disponible (porté en `.claude/skills/zwd-module-builder/`).
- À la première invocation, le skill demandera `test_workspace_path` pour Phase 0 Discovery étape 6 (audit empirique sur production) — fournir un workspace EGOAS de référence si disponible, sinon `skip`.
- Le skill produira `c:\dev\zwd-module-egoas\.zwd-builder.local.yaml` (gitignored).
