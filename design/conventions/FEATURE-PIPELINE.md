---
title: 'Convention FEATURE-PIPELINE — pipeline A→B→C des évolutions'
status: 'active'
last_updated: '2026-04-30'
applies_to: 'toute évolution du module zwd-module ouverte sous `design/features/<slug>/`'
---

# FEATURE-PIPELINE — pipeline A→B→C

## La règle

Toute évolution du module zwd-module suit **3 phases obligatoires**, dans l'ordre, avec un soft gate opérateur entre chaque phase.

| Phase | Objectif | Livrable | Soft gate | Plafond lignes |
|---|---|---|---|---|
| **A — Discovery** | Audit P1/P2/P3, reformulation contextualisée | `discovery.md` | Reformulation + scope cadré | 80 |
| **B — Plan** | Challenge empirique, scope MVH, tours numérotés, recette | `plan.md` | Plan accepté + risques validés | 200 |
| **C — Implémentation** | Tours numérotés exécutés, recette empirique passée, release | `handoff.md` (final, immuable) + commit + tag + GitHub release | Validation post-merge | — |

Aucune phase n'est skippable. Aucune phase ne court-circuite la suivante (Phase B ne commence pas avant validation de A, etc.).

## Phase A — Discovery

### Contenu obligatoire de `discovery.md`

```markdown
---
title: 'Discovery — <feature>'
status: 'phase A — discovery'
last_updated: 'YYYY-MM-DD'
---

# Discovery

## Contexte projet
- Version actuelle : <X.Y.Z>
- Conventions actives : <list>
- Dette éditoriale détectée : <count violations SKILL-A1>

## Demande opérateur reformulée
<demande située dans un workflow opérateur réel ; cite agents / hook concernés>

## Cas d'usage opérateur cible
<workflow concret + point dans le workflow où la feature s'intègre>

## Existants pertinents (P2 — refactor avant création)
| Item | Localisation | Réutilisable / À refactor / À ignorer |

## Audit empirique (P3 — preuve > spéculation)
| Hypothèse de besoin | Preuve observable | Verdict |

## Soft gate opérateur
<reformulation finale + questions explicites à l'opérateur>
```

### Trois principes directeurs (P1/P2/P3)

| # | Principe | Test rapide |
|---|---|---|
| **P1** | Curiosité active sur le projet entier | « Quel cas d'usage opérateur cette amélioration améliore concrètement ? Cite un workflow et un point dans ce workflow. » |
| **P2** | Refactor avant création | Avant d'ajouter X, scan grep sur patterns proches dans `dist/skills/`, `zwd-context.md`, `_zwd/hooks/`. Match ≥ 1 → justifier pourquoi le refactor ne suffit pas. |
| **P3** | Validation empirique > spéculation | Pour chaque règle / hook / capability proposée, fournir un compteur d'incidents observables. Pas de compteur → règle reste **déclarative**, pas runtime. |

## Phase B — Plan

### Contenu obligatoire de `plan.md`

- **§1 — Décisions cadres** validées en Phase A (tableau D1...Dn)
- **§2 — Scope MVH explicite** (IN / OUT / justification empirique)
- **§3 — Découpage en tours** (chronologie d'implémentation, durée estimée, validation par tour)
- **§4 — Pipeline de portage** ou de modification (par composant)
- **§5 — Questions de naming résiduelles** (non-bloquantes MVH si possible)
- **§6 — Spec MVP** des nouveaux composants
- **§7 — Recette empirique** (avant tag, liste de critères vérifiables)
- **§8 — Dépendances et risques** (tableau risque / impact / mitigation)
- **§9 — Soft gate avant Phase C**

### Anti-patterns Phase B

- Plan qui mentionne « probablement », « sans doute » → trancher ou reporter
- Plan sans recette empirique vérifiable → impossible de valider la sortie
- Plan sans découpage en tours → coupure de session = perte de contexte
- Plan qui élargit le scope MVH sans audit empirique → P3 ignoré

## Phase C — Implémentation

### Cycle par tour

1. Lire `plan.md` → identifier le tour courant.
2. Exécuter les actions du tour (créer/modifier/déplacer fichiers).
3. Valider la **recette du tour** (critères §3 du plan).
4. Commit avec message `<type>(<scope>): <résumé>` + référence tour.
5. Soft gate opérateur ou enchaîner tour suivant.

### Production de `handoff.md` final

Voir [HANDOFF-FORMAT.md](HANDOFF-FORMAT.md) pour le squelette obligatoire 12 sections.

### Validation finale avant tag

| # | Critère | Outil |
|---|---|---|
| 1 | Recette empirique du plan §7 passe intégralement | Manual + scripts |
| 2 | `handoff.md` conforme HANDOFF-FORMAT (12 sections) | Lecture |
| 3 | `decisions-journal.md` enrichi de l'entrée du jour | Lecture |
| 4 | `roadmap.md` mis à jour (item retiré, hors-scope ajoutés) | Lecture |
| 5 | `CHANGELOG.md` enrichi de la version cible | Lecture |
| 6 | Bump version dans `dist/skills/zwd-setup/assets/module.yaml` | Grep |
| 7 | Tag SemVer poussé sur GitHub | `gh release view` |

## Garde-fous

- **Discovery toujours exécutée**, même pour une demande « simple ». Peut être condensée mais jamais skippée.
- **Plan jamais skippé**, même si Phase A semble trivialement implémentable. Le plan tranche le scope MVH.
- **Handoff final immuable** sauf correction d'erreur factuelle.
- **Pas de modification d'un handoff finalisé d'une feature passée** — créer une nouvelle feature pour évoluer.

## Lien avec `zwd-module-builder`

Le skill interne [zwd-module-builder](../../dist/skills/zwd-module-builder/) (non déployé dans les workspaces) **applique** ce pipeline. Toute demande d'évolution passe par lui pour garantir le respect des 3 phases et l'application de [SKILL-A1.md](SKILL-A1.md) + [HANDOFF-FORMAT.md](HANDOFF-FORMAT.md).
