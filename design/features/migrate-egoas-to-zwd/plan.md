---
title: 'Plan — migrate-egoas-to-zwd'
status: 'phase B — plan'
last_updated: '2026-05-13'
plafond_lignes: 200
related_discovery: 'design/features/migrate-egoas-to-zwd/discovery.md'
---

# Plan — migrate-egoas-to-zwd

## §1 — Décisions cadres validées Phase A

| # | Décision | Conséquence directe |
|---|---|---|
| D1 | Runtime path `_egoas/` (pas `_zwd/`) | Rétro-compat C:\Ego_SVN ; tous chemins skills + hooks utilisent `_egoas/memory/...`, `_egoas/egoas-court/`, `_egoas/hooks/` |
| D2 | **Merge** `zwd-agent-master` ⊕ `egoas-agent-sitia` → `egoas-agent-sitia` unique | Pas de skill `egoas-agent-master` ; Sitia absorbe complexity 1-5 + soft-gates + state.yaml + restitution §R + context-budget split 80% |
| D3 | `egoas-compose` SKIP v0.1.0 | Reportable v0.2.0 ; EGOAS monolithe Delphi cross-app (Ego.exe + EgoWebSrvc.exe partagent `_UnitSource/`) |
| D4 | `egoas-roadmap` GO MVH | Port direct zwd-roadmap (153 L) |
| D5 | `egoas-memory-cure` = base zwd (230 L) + injections P3 | Inject : staleness tracker + retrieval-misses Levenshtein ≥0.70 + cross-curated relations bidirectionnelles. Skip ego-context promotion scoring 3-critères (compteur 0 prod, report v0.2.0) |
| D6 | `egoas-agent-dev` (BMad-wrappé) + `egoas-dev` (workflow porte directe) coexistent | Modèle zwd respecté |
| D7 | v0.1.0 = MVH complet en 8 tours ; v0.2.0 = compose + ego-context scoring + raffinements post-feedback prod | Pas de split prématuré |

## §2 — Scope MVH

### IN v0.1.0 (livrables Phase C)

- **Agents BMad-wrappés (6)** : `egoas-agent-{analyste, pm, architecte, dev, recetteur, archiviste}`
- **Agents domaine (2)** : `egoas-agent-sitia` (refondée D2), `egoas-agent-technicien-delphi` (promu)
- **Workflows portes directes (12)** : `egoas-{continue, dev, doc-to-md, document, fix-bug, help, memory-cure, migrate-v12, refactor, review, roadmap, setup}`
- **Interne non distribué (1)** : `zwd-module-builder` (déjà en `.claude/skills/`)
- **Hooks runtime (4)** : svn-commit-guard, memory-tag-validate, memory-cure-reminder, restitution-lint
- **Scripts (6)** : build-zip.ps1, bump-version.ps1, deploy-local.ps1, sync-from-manifest.py, validate-module.ps1, install-builder-locally.sh
- **Manifest** : `module-manifest.yaml` complété (20 skills + 4 hooks + N config_variables + leak_check + zip_template)
- **Design** : foundation/initial-plan.md, decisions-journal.md enrichi, maintenance-guide.md, roadmap.md
- **CHANGELOG** : section `[0.1.0]` documentant la livraison
- **Release** : tag `v0.1.0` + GitHub release + zip `releases/egoas-v0.1.0.zip`

### OUT v0.1.0 (report v0.2.0 ou skip)

- `egoas-compose` (D3 — compteur 0)
- `egoas-agent-master` en skill distinct (D2 — fusion sitia)
- `egoas-module-builder` legacy (déprécié — remplacé par `zwd-module-builder` interne)
- Ego-context promotion scoring 3-critères (D5 — compteur 0 prod)
- Refonte profonde des workflows portes (T7 livre versions rebadgées MVH ; raffinement v0.2.0 post-feedback)
- Hooks EGOAS-spécifiques au-delà des 4 standards zwd
- Migration des données mémoire workspace existant `C:\Ego_SVN\_egoas\memory\` (intacte par design — D1 + R7)

### Justification empirique du cut

| Item OUT | Compteur prod observé | Verdict |
|---|---|---|
| `egoas-compose` | 0 cas multi-projet sur 21j prod | SKIP |
| `egoas-agent-master` distinct | Sitia legacy déjà orchestratrice (281 L), bypass directs utilisés | merge |
| Ego-context scoring | 0 promotion validée v2.5 (propositions 04-29 rejetées) | report |
| Workflows tailored EGOAS | Impossible chiffrer avant usage v0.1.0 | rebadge MVH, raffinement v0.2.0 |

## §3 — Découpage en 8 tours

| # | Tour | Objectif | Durée estimée | Recette tour |
|---|---|---|---|---|
| **T1** | Infrastructure repo | Port scripts (6) + hooks (4) + manifest finalisé + `_bmad/custom/config.toml` + module-help.csv | 1 session moyenne | `scripts/validate-module.ps1` passe (structure seule, skills encore vides accepté) |
| **T2** | egoas-setup + assets | Port zwd-setup (435 L → ~450 L) avec runtime `_egoas/` + CLAUDE.md override anti-leak + assets/ego-context.md | 1 session longue | SKILL.md ≤ 500 L, override CLAUDE.md fonctionnel sur workspace test scratch, anti-leak grep vert |
| **T3** | **egoas-agent-sitia refondée** (tour critique) | Fusion master 176 L + sitia legacy 281 L → SKILL.md ≤ 280 L : identité Sitia + complexity 1-5 + routage 6 agents + soft-gates + state.yaml + restitution §R | 1 session longue dédiée | SKILL.md ≤ 280 L, SKILL-A1 grep vert, frontmatter `name: egoas-agent-sitia`, mention complexity 1-5 présente, mention 6 agents enfants présente |
| **T4** | 6 agents BMad-wrappés (batch) | Port zwd-agent-{analyste, pm, architecte, dev, recetteur, archiviste} → egoas-agent-* + injection 4-6 lignes domaine EGOAS (Marie/Jean/Victor/Amélie/Clara/Pauline) | 1 session longue | 6 SKILL.md ≤ 200 L chacun, SKILL-A1 grep vert, parent BMad cité dans frontmatter |
| **T5** | egoas-agent-technicien-delphi | Promotion `.claude/skills/` → `dist/skills/` + audit SKILL-A1 + adapt runtime `_egoas/` | 1 session courte | SKILL.md déplacé, SKILL-A1 grep vert, Amélie identité conservée, mention CP1252↔UTF-8 + build vert présente |
| **T6** | egoas-memory-cure | Base zwd 230 L + injections P3 (staleness + retrieval-misses + cross-curated relations) → ~290 L | 1 session moyenne | SKILL.md ≤ 320 L, 3 injections présentes avec compteur prod cité, ego-context scoring absent (skip D5) |
| **T7** | 10 workflows portes (batch) | Port zwd-{continue, dev, doc-to-md, document, fix-bug, help, refactor, review, roadmap} + port direct egoas-migrate-v12 legacy (226 L → tel quel) | 1 session longue | 10 SKILL.md ≤ 200 L chacun (sauf migrate-v12 ≤ 250), SKILL-A1 grep vert, frontmatter cohérent |
| **T8** | Design + recette + release | foundation/initial-plan.md + decisions-journal.md enrichi + maintenance-guide.md + roadmap.md + handoff.md final + CHANGELOG + tag + GitHub release | 1 session moyenne | Recette §7 (14 critères) intégralement verte, handoff conforme HANDOFF-FORMAT 12 sections, tag `v0.1.0` poussé |

Total estimé : 7-8 sessions de travail intensif. Commits atomiques par tour (ou par tranche cohérente intra-tour).

## §4 — Pipeline portage par composant (template)

Pour chaque skill à porter (excepté T3 et T5 qui ont leur protocole propre) :

1. Lire `C:\dev\zwd-module\dist\skills\zwd-X\SKILL.md` (référence cible).
2. Lire `C:\dev\egoas-module\dist\skills\egoas-X\SKILL.md` (legacy, si existe).
3. Diff sémantique : noter (a) ce que zwd a de mieux, (b) ce qu'egoas avait d'unique et justifié empiriquement.
4. Repartir du squelette zwd-X (P2 : refactor avant création).
5. Renommer frontmatter `name: egoas-X` + adapter `description`.
6. Adapter triggers (`/zwd-X` → `/egoas-X`), agents enfants (`zwd-agent-*` → `egoas-agent-*`), runtime paths (`_zwd/` → `_egoas/`).
7. Injecter sections domaine EGOAS uniquement si compteur P3 prod (sinon, déclaratif au plus en commentaire — pas de runtime spéculatif).
8. Filtrer SKILL-A1 : grep `désormais|ne…plus|migré vers|anciennement|depuis v0` → réécrire en intemporel.
9. Update `dist/skills/egoas-setup/assets/module-help.csv` + `module-manifest.yaml`.

## §5 — Naming résiduel non-bloquant

| Item | Décision |
|---|---|
| Préfixe skills | `egoas-*` partout (sauf `zwd-module-builder` interne) |
| Runtime path | `_egoas/` (D1) |
| Hook PreToolUse commit guard | `svn-commit-guard.py` (legacy egoas, plus pertinent que `vcs-commit-guard` générique pour workflow SVN Delphi) |
| Variables config TOML | `[modules.egoas]` ou `[zwd]` ? → **`[zwd]`** (logique : config zwd-architecture, dérivé code module = egoas) à confirmer T2 |
| Frontmatter `name` du skill builder | `zwd-module-builder` (inchangé, identité maintenue) |

## §6 — Spec MVP nouveaux composants

### `egoas-agent-sitia` v0.1.0 (refonte T3)

- Triggers : `/egoas`, `/egoas-agent-sitia`, "appelle Sitia", "convoque la cour EGOAS"
- Hérite zwd-agent-master : modes complexité 1-5 (case-brief → PRD → architecture → epics → final), soft-gates inter-phases, state.yaml maintenance pour `/egoas-continue`, restitution §R (tableaux ≥3 items, synthèse 3-niveaux), context-budget 80% split trigger
- Hérite egoas-agent-sitia legacy : routage Marie/Jean/Victor/Amélie/Clara/Pauline, planning phase sacrée (case-brief TOUJOURS produit niv ≥1), no-delegation silent, ancrage domaine EGO Agentic Suite v2
- Memory : tags `[sitia][propose-curated:<type>]`, écriture `_egoas/memory/daily/`, SEULE autorisée pour `curated/*.md` via `/egoas-memory-cure`
- Output structuré : case-brief.md, PRD.md, architecture.md, epics-stories.md, final.md selon niveau
- Plafond SKILL.md : 280 L

### `egoas-memory-cure` v0.1.0 (T6)

- Base : zwd-memory-cure (230 L) — 8 étapes step 1-8
- Inject staleness tracker (`_egoas/memory/staleness.md`) : last_cited_at ≥ 30j OR cure_count ≥ 4 → candidat informatif. Compteur P3 : 19 retrieval-misses prod résolus.
- Inject retrieval-misses détection (step 1-bis) : Levenshtein ≥ 0.70 OR ≥ 2 keywords communs → propositions dupliquant ancres existantes. Compteur P3 : 19 cas résolus cures 04-29 → 05-13.
- Inject cross-curated relations bidirectionnelles step 2-bis (`<!-- related: #anchor1, #anchor2 -->` max 5 par anchor). Compteur P3 : 13 relations posées cure 05-13.
- Skip ego-context promotion scoring 3-critères (D5, report v0.2.0).
- Cadence : vendredi PM, rappel `memory-cure-reminder.py` SessionStart non-bloquant >7j.
- Plafond SKILL.md : 320 L.

## §7 — Recette empirique avant tag v0.1.0

| # | Critère | Outil de vérification |
|---|---|---|
| 1 | `dist/skills/egoas-*` : 20 skills présents (6 BMad-wrappés + 2 domaine + 12 workflows) | `ls` + comparaison liste manifest |
| 2 | Aucun skill `egoas-agent-master` (D2) | `ls dist/skills/ \| grep -i master` → vide |
| 3 | Aucun skill `egoas-compose` (D3) | `ls dist/skills/ \| grep -i compose` → vide |
| 4 | `scripts/validate-module.ps1` passe sans erreur | exécution PowerShell |
| 5 | Aucun match `Romain\|r\.molle\|rorororopo` dans `dist/skills/` (hors whitelist) | grep |
| 6 | `scripts/build-zip.ps1 -Version 0.1.0` produit `releases/egoas-v0.1.0.zip` propre | exécution + unzip vérif |
| 7 | `module-manifest.yaml` complété (skills + hooks + config_variables + leak_check) | lecture diff vs stub |
| 8 | `_bmad/custom/config.toml` propre + `[zwd]` documentée | lecture |
| 9 | Aucun mot SKILL-A1 banni dans SKILL.md (`désormais\|ne…plus\|migré vers\|anciennement\|depuis v0`) | grep |
| 10 | `handoff.md` conforme HANDOFF-FORMAT 12 sections | lecture manuelle |
| 11 | `CHANGELOG.md` enrichi `[0.1.0]` | lecture |
| 12 | `design/decisions-journal.md` enrichi (D1-D7) | lecture |
| 13 | `design/foundation/initial-plan.md` documente origine fork zwd + héritage egoas | lecture |
| 14 | Tag SemVer `v0.1.0` poussé + GitHub release créée | `gh release view v0.1.0` |

## §8 — Dépendances & risques

| # | Risque | Impact | Mitigation |
|---|---|---|---|
| R1 | Fusion sitia+master ambiguë (identité métier + architecture étendue) | SKILL.md dépasse 300 L, dette SKILL-A1 | T3 isolé, draft itéré, plafond strict 280 L, revue ligne par ligne |
| R2 | T7 batch 10 workflows livre "skills rebadgés zwd" peu différenciés | v0.1.0 = MVP léger sur tailoring domaine | Critère P1 par skill ("quel cas EGOAS concret ?"). Réponse absente → marqué `zwd-fork pur` en commentaire frontmatter, raffinement v0.2.0 |
| R3 | Production `_egoas/memory/` existant C:\Ego_SVN | `egoas-setup` casse 30 décisions / 62 idiomes / 23 bugfixes | T2 : `egoas-setup` détecte `_egoas/` existant et **n'écrase pas** ; merge interactif obligatoire |
| R4 | `egoas-migrate-v12` port direct référence Delphi 10.3 hardcodé | Skill cassé sur autre version Delphi | Port tel quel, signaler limitation dans `description` + section dédiée |
| R5 | `_bmad/config.toml` installer-managed | Édits manuels perdus à relance setup | Variables EGOAS uniquement dans `_bmad/custom/config.toml` (committed) + `_bmad/custom/config.user.toml` (gitignored) |
| R6 | Python ≥3.11 (zwd) vs Python ≥3.7 (egoas legacy) | Workspaces sans Python 3.11 cassés | Aligner sur Python 3.11 (déjà bumpé zwd v0.3.0, `tomllib` stdlib requis) |
| R7 | Structure curated workspace existant | Si nouvelle structure diffère, données perdues | Conserver à l'identique : `_egoas/memory/curated/{decisions,idioms,bugfixes,user-preferences}.md` + `index.md` + `cure-log.md` + `daily/*.md` (D1) |

## §9 — Soft gate avant Phase C

Opérateur valide avant exécution T1 :

- [ ] Découpage 8 tours acceptable (T3 critique isolé, T7 batch 10 workflows accepté)
- [ ] Plafonds lignes par SKILL acceptés (sitia 280 / memory-cure 320 / agents 200 / workflows 200)
- [ ] Recette §7 (14 critères) couvre les attendus
- [ ] Risques §8 (R1-R7) jugés gérables
- [ ] Cadence commits : atomiques par tour (ou tranche intra-tour cohérente)
- [ ] Pas de commit/push pendant T1-T7 sur master ; merge final à T8 après validation handoff

Réponse attendue : "GO Phase C" + (optionnel) tour de démarrage choisi (par défaut T1).
