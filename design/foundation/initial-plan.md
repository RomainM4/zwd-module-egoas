---
title: 'Plan initial — zwd-module-egoas v0.1.0'
status: 'frozen — v0.1.0 released'
last_updated: '2026-05-13'
---

# Plan initial — construction zwd-module-egoas v0.1.0

Ce document décrit la **construction unique** du module `zwd-module-egoas` v0.1.0. Il est **gelé** après livraison v0.1.0 — toute évolution future vit dans `design/features/<slug>/`.

## Origine

`zwd-module-egoas` est un **fork architectural** combinant deux modules parents :

| Parent | Rôle | Apport |
|---|---|---|
| [zwd-module](https://github.com/RomainM4/zwd-module) v0.3.0 | Template architecture | Mémoire-optimisée curated/daily/cure-log + pipeline FEATURE-PIPELINE A→B→C + manifest SsoT + hooks runtime + scripts build/validate/bump + conventions DEV-MEMORY-LAYOUT/SKILL-A1/HANDOFF-FORMAT |
| [egoas-module](https://github.com/RomainM4/egoas-module) v2.6.0 | Module legacy domaine | Identité Sitia + cour EGOAS (Marie, Jean, Victor, Amélie, Clara, Pauline) + workflows Delphi (migrate-v12, copy_from/to_source, build_project) + 21 jours d'usage production validés C:\Ego_SVN |

Le fork **n'est pas un merge naïf** : c'est une **refonte structurelle** qui démarre du squelette zwd (mémoire-optimisée) et **réinjecte** uniquement les acquis EGOAS validés empiriquement (P3 — compteurs prod).

## Construction en 8 tours (feature `migrate-egoas-to-zwd`)

| Tour | Livrable | Référence handoff |
|---|---|---|
| T1 | Infrastructure (manifest, scripts paramétrés, dist docs) | §3 plan.md |
| T2 | egoas-setup + assets (runtime _egoas/, CLAUDE.md override, hooks, scripts) | §3 plan.md |
| T3 | egoas-agent-sitia refondue (fusion master + sitia, D2) | §3 plan.md |
| T4 | 6 agents BMad-wrappés (Marie, Jean, Victor, dev, Clara, Pauline) | §3 plan.md |
| T5 | egoas-agent-technicien-delphi (Amélie) — promotion .claude/ → dist/ | §3 plan.md |
| T6 | egoas-memory-cure (base zwd + 3 injections P3 validées prod) | §3 plan.md |
| T7 | 10 workflows portes directes (batch zwd + port direct egoas-migrate-v12) | §3 plan.md |
| T8 | design artefacts + handoff final + CHANGELOG + bump + tag v0.1.0 | §8 plan.md |

## Décisions cadres v0.1.0

Sept décisions D1-D7 validées soft gate Phase A. Voir `design/decisions-journal.md` 2026-05-13 pour le détail.

## Audit empirique de référence (Phase 0 Discovery)

Trois sources auditées en parallèle avant Phase A :

1. **Legacy** `C:\dev\egoas-module\` : 19 skills (3 800 L cumulées), memory-cure 402 L, setup 531 L, 6 tours archivés, 7 branches feature, decisions-journal 200+ L.
2. **Référence cible** `C:\dev\zwd-module\` v0.3.0 : 20 skills condensés, memory-cure 230 L, agent-master 176 L, manifest SsoT 84 L, 5 features avec handoff final, conventions × 4.
3. **Production** `C:\Ego_SVN\_egoas\memory\` (21 jours) : 30 décisions, 62 idioms, 23 bugfixes, 12 user-preferences, 7 cures, 19 retrieval-misses résolus via cross-curated, incident XMLDoc 131 violations rétro révélé cure 05-07.

## Pourquoi ces choix

- **Repartir de zwd (mémoire-optimisée)** plutôt que d'egoas (dette éditoriale accumulée) : P2 — refactor avant création.
- **Injecter uniquement les acquis EGOAS avec compteur P3** : staleness + retrieval-misses + cross-curated relations (validés cure 05-13).
- **Conserver runtime `_egoas/`** : rétro-compat 21 jours production C:\Ego_SVN.
- **Conserver agents domaine immuables** : Sitia + Amélie Delphi (contrainte MIGRATION-PROMPT).
- **Fusion master ⊕ sitia** : pas de double porte d'orchestration concurrente (D2).
- **Skip compose + ego-context scoring** : compteurs 0 prod (D3, D5).

## État post-livraison v0.1.0

Pipeline complet opérationnel : `/egoas-setup` provisionne le workspace, `/egoas-agent-sitia` orchestre A→B→C, les 6 agents BMad-wrappés produisent leurs livrables, Amélie code en Delphi UTF-8 → SVN CP1252, Clara recetteuse, Pauline archiviste, memory-cure hebdo vendredi. Voir `design/features/migrate-egoas-to-zwd/handoff.md` pour la spec détaillée des composants.
