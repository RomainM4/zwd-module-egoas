---
title: 'Discovery — migrate-egoas-to-zwd'
status: 'phase A — discovery'
last_updated: '2026-05-13'
---

# Discovery — migrate-egoas-to-zwd

## Contexte projet
- Version actuelle : `zwd-module-egoas` v0.0.0 (squelette nu, dérivé fork zwd v0.3.0 + héritage egoas-module v2.6.0).
- Conventions actives : SKILL-A1, HANDOFF-FORMAT, FEATURE-PIPELINE, DEV-MEMORY-LAYOUT (4 fichiers, copiés depuis zwd v0.3.0, ≤ 100 L chacun).
- État dist/skills/ : vide. `.claude/skills/` : 2 agents domaine portés (sitia, technicien-delphi) + zwd-module-builder interne. Manifest stub.
- Dette éditoriale Source legacy : non scannée formellement — risque élevé (egoas v2.6.0 a accumulé 19 SKILL.md totalisant ~3 800 L, dont memory-cure 402 L et setup 531 L).

## Demande opérateur reformulée
Porter le module legacy `egoas-module` (C:\dev\egoas-module, v2.6.0, 19 skills, 6 tours archivés, 7 branches feature, 1 200+ L de module-plan) vers la **nouvelle architecture mémoire-optimisée** dérivée de `zwd-module` v0.3.0. **Refonte, pas copier-coller** : démarrer du squelette zwd condensé (memory-cure 230 L, setup 435 L, agent-master 176 L) et **réinjecter** les acquis EGOAS validés par 21 jours de production sur `C:\Ego_SVN` (30 décisions, 62 idiomes, 23 bugfixes, 7 cures, 19 retrieval-misses résolus). Préfixe `egoas-*` partout. Slug feature : `migrate-egoas-to-zwd`. Livrable cible : `egoas-v0.1.0.zip` propre + handoff final.

## Cas d'usage opérateur cible
Workflow opérateur EGO_SVN : `/egoas-agent-master <case>` → arbitrage complexité 1-5 → routage Marie/Jean/Victor/Amélie/Clara/Pauline (agents BMad-wrappés) **OU** invocation directe domaine (`/egoas-agent-sitia` orchestratrice EGOAS, `/egoas-agent-technicien-delphi` Amélie Delphi). Points d'intégration : (a) curation mémoire hebdo `/egoas-memory-cure` aligné pipeline `_zwd/memory/curated|daily|cure-log` (gain optimisé) ; (b) workspace setup `/egoas-setup` override CLAUDE.md anti-leak natif Claude Code (validé incident production v2.4.3) ; (c) workflows portes directes (fix-bug, refactor, review, dev, continue, document, doc-to-md, migrate-v12, help).

## Existants pertinents (P2 — refactor avant création)
| Item | Localisation | Stratégie |
|---|---|---|
| 17 SKILL.md génériques egoas-* | `C:\dev\egoas-module\dist\skills\` | **Partir de zwd-X**, injecter domaine EGOAS (P2 : zwd est mémoire-optimisé, egoas v2.6.0 a accumulé dette) |
| egoas-agent-sitia, egoas-agent-technicien-delphi | `.claude/skills/` (déjà ici) | **Promouvoir** vers `dist/skills/` après revue SKILL-A1 (sitia 281 L, tech-delphi 145 L) |
| egoas-module-builder (legacy) | `C:\dev\egoas-module\dist\skills\` | **Skip** — zwd-module-builder (interne, non distribué) déjà porté |
| Conventions egoas (SKILL-A1, handoff-format) | `C:\dev\egoas-module\design\conventions\` | **Ignorer** — versions zwd v0.3.0 (4 conventions) déjà en place, plus complètes |
| decisions-journal, module-plan, branches/, tours/ legacy | `C:\dev\egoas-module\design\` | **Archéologie** — fusionner les décisions structurelles non encore propagées dans `design/foundation/` + `decisions-journal.md` |
| Manifest zwd | `C:\dev\zwd-module\module-manifest.yaml` (84 L) | **Refactor** stub egoas avec 17 + 2 + internal + 4 hooks + 9 config_variables + leak_check (déjà partiellement) |
| Hooks runtime zwd (4) | `C:\dev\zwd-module\dist\skills\zwd-setup\assets\hooks\` | **Porter direct** (renommer `vcs-commit-guard` → `svn-commit-guard` côté EGOAS si besoin) |
| Scripts zwd (6) | `C:\dev\zwd-module\scripts\` | **Porter direct** (build-zip, bump-version, validate-module, sync-from-manifest, deploy-local) |
| egoas-migrate-v12 (domaine) | `C:\dev\egoas-module\dist\skills\egoas-migrate-v12\` | **Port direct** (226 L, spécifique EGOAS, pas d'équivalent zwd) |

## Audit empirique (P3 — preuve > spéculation)
| Hypothèse | Preuve observable (cures C:\Ego_SVN + CHANGELOG egoas) | Verdict |
|---|---|---|
| CLAUDE.md override anti-leak nécessaire | Incident v2.4.3 (Amélie a leaké propositions dans `~/.claude/projects/*/memory/` au lieu de `_egoas/memory/daily/`). zwd-setup l'a déjà intégré. | **GO** runtime |
| Hook `memory-tag-validate` PreToolUse utile | Tags `[propose-curated]` malformés sans suffixe (bug hook v2.4.0). zwd a le hook. | **GO** runtime |
| Hook `memory-cure-reminder` SessionStart utile | 7 cures en 21 jours sur Ego_SVN (cadence vendredi tenue + autonomous fills). | **GO** runtime |
| Staleness tracker + retrieval-misses (egoas v2.4) | 19 retrieval-misses cumulés résolus via relations cross-curated cure 05-13. **Valeur empirique forte**. | **GO** porte dans `egoas-memory-cure` (au-delà du zwd condensé) |
| Cross-curated relations bidirectionnelles | 13 relations posées cure 05-13, résolvent fragmentation 62 idiomes. | **GO** porte dans `egoas-memory-cure` |
| Ego-context promotion scoring 3-critères | Documenté mais propositions 04-29 jamais intégrées en v2.5. **Compteur faible** (0 promotion validée). | **REPORT v0.2.0** (déclaratif Phase A, pas runtime) |
| Orchestrateur master complexity 1-5 | Pas d'équivalent egoas (Sitia ≠ master). UX gain documenté zwd. | **GO** — port `egoas-agent-master` depuis `zwd-agent-master` (176 L) |
| `egoas-compose` (multi-projet) | EGOAS = monolithe Delphi (Ego.exe + EgoWebSrvc.exe partagent `_UnitSource/`). **Compteur 0**. | **REPORT v0.2.0** (ou skip) |
| `egoas-roadmap` (markers HTML) | Pas de besoin éprouvé production, mais utile tout projet (cure 05-13 a montré JOB-* tracking informel). | **GO MVH si peu coûteux**, sinon report |
| `egoas-agent-dev` (BMad-wrappé) distinct de `egoas-dev` (workflow) | egoas-dev (147 L) est workflow porte directe `bmad-quick-dev`. zwd a les deux. | **GO** porte les deux (déjà 2 entrées séparées) |
| Runtime `_egoas/` vs `_zwd/` | C:\Ego_SVN production utilise `_egoas/memory/` (21j stable, 7 cures). Rebrand = casse migration prod. | **`_egoas/`** confirmé (rétro-compat workspace prod) |
| Compteurs incident XMLDoc / paraphrase-override | 131 violations rétro révélées cure 05-07. Concerne contenu domaine (curated/), **pas** structure skills. | **N/A migration** (mais signal règle stricte → `egoas-agent-technicien-delphi` doit garder XMLDoc obligatoire) |

## Soft gate opérateur

**Reformulation finale** : *je porte 17 skills génériques egoas-* en partant de leurs équivalents zwd-* (mémoire-optimisée), injecte le domaine EGOAS validé empiriquement, promeus les 2 agents domaine de `.claude/skills/` vers `dist/skills/`, port egoas-migrate-v12 direct, ajoute egoas-agent-master + egoas-agent-dev + egoas-roadmap (présents zwd, absents egoas), skip egoas-compose, runtime `_egoas/` (rétro-compat C:\Ego_SVN), pipeline FEATURE-PIPELINE A→B→C strict, livre v0.1.0.*

**Questions explicites à trancher avant Phase B** :

1. **Runtime `_egoas/` ou `_zwd/` ?** — *Réco GO `_egoas/`* (rétro-compat workspace prod ; 21j stables ; rebrand = casse). Confirme ?
2. **`egoas-agent-master` orchestrateur 1-5 ?** — *Réco GO* (port direct zwd-agent-master 176 L ; UX gain sur sitia bypass-only). Confirme ?
3. **`egoas-compose` multi-projet ?** — *Réco SKIP v0.1.0* (EGOAS monolithe, compteur 0). Confirme ou report v0.2.0 ?
4. **`egoas-roadmap` ?** — *Réco GO si MVH* (utile tout projet, JOB-* informels en prod). Confirme ?
5. **`egoas-memory-cure` — niveau de sophistication ?** — *Réco* : partir de zwd (230 L) + injecter staleness tracker + retrieval-misses + relations cross-curated (validés P3 cure 05-13). Ego-context scoring reporté v0.2.0 (compteur 0). Confirme ?
6. **`egoas-agent-dev` (BMad-wrappé) en plus de `egoas-dev` (workflow) ?** — *Réco GO les deux* (zwd les distingue, egoas avait fusion implicite). Confirme ?
7. **Scope v0.1.0 = livrer tout ce qui précède OU split en v0.1 (skills core) puis v0.2 (master + roadmap + agent-dev) ?** — *Réco* : v0.1.0 = **tout MVH** (master + 17 skills + 2 domaine + roadmap), v0.2.0 = compose + ego-context scoring + raffinements post-feedback prod. Confirme ?

Réponses attendues : « oui à tout » OU précisions par numéro. Une fois validées, je rédige `plan.md` Phase B (≤ 200 L) avec tours numérotés, recette empirique, scope MVH gravé.

## Soft gate — réponses opérateur (2026-05-13)

| # | Question | Décision opérateur |
|---|---|---|
| 1 | Runtime `_egoas/` vs `_zwd/` | ✅ **`_egoas/`** (rétro-compat C:\Ego_SVN) |
| 2 | `egoas-agent-master` orchestrateur 1-5 | ⚠️ **Merge** : pas de skill distinct ; logique master 1-5 absorbée dans `egoas-agent-sitia` (identité Sitia conservée, architecture zwd-agent-master injectée) |
| 3 | `egoas-compose` v0.1.0 | ✅ **SKIP v0.1.0** (monolithe, compteur 0) |
| 4 | `egoas-roadmap` | ✅ **GO MVH** |
| 5 | `egoas-memory-cure` sophistication | ✅ Base zwd + staleness + retrieval-misses + cross-curated relations ; ego-context scoring **report v0.2.0** |
| 6 | `egoas-agent-dev` + `egoas-dev` | ✅ **GO les deux** (agent BMad-wrappé + workflow porte directe) |
| 7 | Scope v0.1.0 | ✅ **Tout MVH** ; v0.2.0 = compose + ego-context scoring + raffinements |

**Conséquence D2** : `egoas-agent-sitia` v0.1.0 = refonte unique fusionnant identité Sitia legacy (281 L, orchestratrice Phase A-B-C, routage 6 agents) + architecture `zwd-agent-master` (176 L, complexity 1-5, soft-gates, state.yaml, context-budget split, restitution §R). Aucune route `/egoas-agent-master`. La fusion est traitée comme un tour Phase B dédié (T4 dans le plan).
