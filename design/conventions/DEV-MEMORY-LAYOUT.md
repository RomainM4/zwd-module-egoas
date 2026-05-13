---
title: 'Convention DEV-MEMORY-LAYOUT — structure du dossier `design/`'
status: 'active'
last_updated: '2026-04-30'
applies_to: 'le dossier `design/` du repo zwd-module'
---

# DEV-MEMORY-LAYOUT — structure du dossier `design/`

## La règle

Le dossier `design/` du repo zwd-module est **la mémoire de développement** du module. Sa structure est **fixe** et standardisée. Toute déviation (ajout de dossier, renommage, restructuration) requiert une feature dédiée et un bump major du module.

## Layout fixe

```
design/
├── README.md                    [obligatoire]   point d'entrée mainteneur
├── conventions/
│   ├── README.md                [obligatoire]   index des conventions
│   ├── SKILL-A1.md              [obligatoire]   état pas évolution
│   ├── HANDOFF-FORMAT.md        [obligatoire]   squelette handoff
│   ├── FEATURE-PIPELINE.md      [obligatoire]   pipeline A→B→C
│   ├── DEV-MEMORY-LAYOUT.md     [obligatoire]   ce fichier
│   └── <autres>.md              [optionnel]     conventions ajoutées par features futures
├── decisions-journal.md         [obligatoire]   chronologique append-only
├── maintenance-guide.md         [obligatoire]   procédures opérationnelles
├── roadmap.md                   [obligatoire]   forward-looking
├── foundation/                  [obligatoire]   construction initiale frozen
│   ├── README.md
│   ├── initial-plan.md
│   └── tour-N-XXX/              [optionnel]     snapshots tours d'origine
└── features/                    [obligatoire]   features post-fondation
    ├── README.md
    └── <slug>/
        ├── discovery.md         [phase A obligatoire]
        ├── plan.md              [phase B obligatoire]
        ├── handoff.md           [phase C obligatoire, final, immuable]
        └── work/                [optionnel, gitignored]
```

## Rôle de chaque élément

| Élément | Rôle | Mutabilité |
|---|---|---|
| `README.md` | Point d'entrée cold-read mainteneur | mutable patch |
| `conventions/` | Règles transverses stables | conventions ajoutables, jamais supprimées |
| `decisions-journal.md` | Décisions atomiques chronologiques | **append-only** (jamais réécrit) |
| `maintenance-guide.md` | Procédures (release, bump, tests) | mutable patch |
| `roadmap.md` | Forward-looking now/next/later/parking-lot | mutable continu |
| `foundation/` | Construction initiale | **frozen** post-v0.1.0 |
| `features/<slug>/discovery.md` | Phase A | mutable pendant phase A, frozen après |
| `features/<slug>/plan.md` | Phase B | mutable pendant phase B, frozen après |
| `features/<slug>/handoff.md` | Phase C, état final | **immuable** sauf correction factuelle |
| `features/<slug>/work/` | Scratch session | gitignored, libre |

## Ce qui ne va PAS dans `design/`

| Si c'est… | Ça va dans… |
|---|---|
| Code livrable du module | `dist/skills/<skill-name>/` |
| Scripts de build / validation / déploiement | `scripts/` |
| Templates assets (CLAUDE.md, hooks, module.yaml) | `dist/skills/zwd-setup/assets/` |
| État runtime workspace (`_zwd/`) | **Hors repo** (workspace utilisateur) |
| Tests d'intégration / smoke tests | `_bench/` (à créer si besoin) |

## Évolution du layout lui-même

Pour modifier la structure de `design/` (ajouter / renommer / supprimer un élément du layout fixe ci-dessus) :

1. Créer une feature `design-layout-vN` dans `features/`
2. Justifier l'évolution dans `discovery.md` avec audit P3 (incidents observables liés au layout actuel)
3. Bump **major** du module (rupture de contrat mémoire dev)
4. Mettre à jour cette convention dans la même feature
5. Migrer les fichiers existants si renommage

## Lien avec autres conventions

- [FEATURE-PIPELINE.md](FEATURE-PIPELINE.md) — décrit ce qui vit dans `features/<slug>/`
- [HANDOFF-FORMAT.md](HANDOFF-FORMAT.md) — décrit le contenu de `features/<slug>/handoff.md`
- [SKILL-A1.md](SKILL-A1.md) — applicable à tous les fichiers chargés par les skills (`dist/`)

## Pourquoi cette règle

Sans layout fixe documenté, la mémoire de développement dérive : dossiers à sémantique floue, fichiers orphelins, archéologie nécessaire pour retrouver une décision, mélange entre artefacts vivants et historique. Une structure standardisée :

1. Permet à un futur mainteneur de retrouver l'information sans archéologie
2. Force la discipline de tri à l'écriture (pas de fichier orphelin)
3. Rend les évolutions du layout visibles (bump major requis)
