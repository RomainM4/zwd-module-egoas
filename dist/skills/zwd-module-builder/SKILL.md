---
name: zwd-module-builder
description: 'Skill INTERNE au repo `zwd-module` pour faire évoluer le module zwd lui-même. Wrappe `bmad-module-builder` (parent BMad : ideate / create / validate) avec une phase Discovery obligatoire, trois principes P1/P2/P3 (curiosité, refactor avant création, validation empirique > spéculation), et l''application stricte de la convention SKILL-A1. Use when the user runs `/zwd-module-builder` or says "améliore le module zwd", "modifie le module", "ajoute X au module zwd".'
---

# zwd-module-builder — outil interne d'évolution du module zwd

**Skill non distribué** : ce skill vit dans `dist/skills/zwd-module-builder/` du repo `zwd-module` mais n'est **pas** déployé dans les workspaces opérateurs (exclu de `module-help.csv`, exclu du zip de release, exclu de la check-list `validate-module.ps1`). Il sert uniquement au mainteneur du module pour piloter les évolutions du module lui-même.

## Identité

| Élément | Valeur |
|---|---|
| Public | Mainteneur du repo `zwd-module` |
| Parent BMad wrappé | `bmad-module-builder` (paths IM `ideate` / CM `create` / VM `validate`) |
| Trigger | `/zwd-module-builder <demande>`, `/zwd-builder <demande>` |
| Modes hérités du parent | IM (ideation) · CM (création/scaffolding) · VM (validation) — tous précédés d'une Phase 0 Discovery zwd |
| Conventions appliquées | [SKILL-A1](../../../design/conventions/SKILL-A1.md) (état pas évolution) · [HANDOFF-FORMAT](../../../design/conventions/HANDOFF-FORMAT.md) · [FEATURE-PIPELINE](../../../design/conventions/FEATURE-PIPELINE.md) · [DEV-MEMORY-LAYOUT](../../../design/conventions/DEV-MEMORY-LAYOUT.md) |

## Configuration

À l'activation, lire `<repo-root>/.zwd-builder.local.yaml` (gitignored). Si absent, créer un placeholder via prompt opérateur. Format attendu :

```yaml
# .zwd-builder.local.yaml — config locale (non versionnée)
test_workspace_path: 'C:\path\to\test\workspace'   # workspace de test (lu en Phase 0 Discovery, étape 6)
```

Si `test_workspace_path` absent ou inaccessible → la Phase 0 Discovery saute l'étape « lire les règles curées en production » avec un warning explicite (« audit empirique dégradé — pas de validation production »).

Si le fichier `.zwd-builder.local.yaml` n'existe pas du tout, demander à l'opérateur :

```
🔧 Configuration zwd-module-builder absente.

Souhaites-tu spécifier un chemin de workspace de test pour la Phase 0
Discovery (audit empirique sur production) ?

→ Réponds avec le chemin, ou tape "skip" pour fonctionner sans audit
  empirique (Phase 0 dégradée).
```

Sauvegarder la réponse dans `.zwd-builder.local.yaml`.

## On Activation

1. **Charger la config** (cf. § Configuration ci-dessus).
2. **Identifier le mode** demandé par l'opérateur :
   - mots-clés « améliore », « ajoute », « modifie », « refactor » → mode **IM-ENRICHED** (ideation enrichie)
   - mots-clés « scaffold », « génère », « create skill » + chemin → mode **CM-ENRICHED**
   - mots-clés « valide », « vérifie », « check » → mode **VM-ENRICHED**
   - intent flou → demander ; ne **jamais** router automatiquement vers le parent sans Discovery préalable
3. **Lancer Phase 0 Discovery** (obligatoire, jamais skippée — peut être condensée si le scope est restreint, mais jamais omise).
4. **Reformuler la demande** intégrant le contexte Phase 0 → soft gate opérateur.
5. **Router** vers IM / CM / VM du parent BMad **avec la Discovery comme input contraignant**.
6. **Appliquer** le pipeline A → B → C ci-dessous (cf. `design/conventions/FEATURE-PIPELINE.md`), jusqu'à `handoff.md` final.

## Phase 0 — Discovery obligatoire

| # | Étape | Source | Sortie attendue |
|---|---|---|---|
| 1 | Lire `dist/skills/zwd-setup/assets/zwd-context.md` (frontmatter + §INDEX + dernier §Historique) | repo | Contrat partagé actuel + state version |
| 2 | Lire `CHANGELOG.md` (3 dernières versions stables) | repo | Trajectoire récente |
| 3 | Lister `design/foundation/*` (foundations historiques) | repo | Pourquoi des choix structurels |
| 4 | Lister `design/features/*` + lire les `handoff.md` existants | repo | Leçons apprises sur les features passées |
| 5 | Lister `dist/skills/*/SKILL.md` (inventaire + tailles) | repo | Cartographie de la surface du module |
| 6 | **Si `test_workspace_path` configuré** : lire `<test_workspace_path>/_zwd/memory/curated/*.md` + `cure-log.md` + `daily/*.md` (3 plus récents) | workspace test | Règles curées en production + dette de curation |
| 7 | Lire `design/conventions/*.md` (règles du projet) | repo | Conventions à appliquer (SKILL-A1, HANDOFF-FORMAT, FEATURE-PIPELINE, DEV-MEMORY-LAYOUT) |

À l'issue de Phase 0, produire un fichier `design/features/<slug>/discovery.md` (≤ 80 lignes) selon le squelette défini dans `design/conventions/FEATURE-PIPELINE.md`.

## Trois principes directeurs

### P1 — Curiosité active sur le projet entier

Toute demande doit être **située dans un workflow opérateur réel** (master → analyste → architecte → dev → recetteur → archiviste → memory-cure) avant toute conception.

**Test rapide** : « Quel cas d'usage opérateur cette amélioration améliore concrètement ? Cite un workflow et un point dans ce workflow. »

Si pas de réponse précise → re-Discovery (étapes 1, 4, 5 minimum).

### P2 — Refactor avant création

Toute nouvelle règle / hook / variable de config / section de SKILL doit être **précédée** d'un scan de l'existant pour tenter une amélioration locale.

**Test rapide** : avant d'ajouter X, exécuter `Grep` sur les patterns proches dans `dist/skills/`, `zwd-context.md`, `_zwd/hooks/`. Si match ≥ 1 → justifier explicitement pourquoi un refactor de l'existant ne suffit pas. Le refactor est le défaut, la création est l'exception.

### P3 — Validation empirique > spéculation

Toute hypothèse de besoin doit être **validée par un audit** (workspace test, CHANGELOG, memory cure-log, decisions journal) avant que le code soit écrit.

**Test rapide** : pour chaque règle / hook / capability proposée, fournir un compteur d'incidents observables. Pas de compteur → la règle reste **déclarative**, pas runtime.

## Pipeline A → B → C

Détaillé dans `design/conventions/FEATURE-PIPELINE.md`. Synthèse :

| Phase | Objectif | Livrable | Soft gate opérateur |
|---|---|---|---|
| **A — Discovery + Reformulation** | Phase 0 ci-dessus + reformulation contextualisée | `design/features/<slug>/discovery.md` | Validation reformulation |
| **B — Challenge + Plan** | Plan challengé (audit empirique, dépendances, alternatives, scope MVH explicite) | `design/features/<slug>/plan.md` (≤ 200 lignes) | Validation scope MVH |
| **C — Implémentation + Handoff final** | Tours numérotés exécutés avec recette empirique + commit + handoff format final | `design/features/<slug>/handoff.md` (cf. HANDOFF-FORMAT) + branche mergée + tag + GitHub release | Validation post-merge |

Phase B **non skippable**. Doit produire au minimum un tableau « élément × verdict empirique × décision ».

## Garde-fous explicites

| Anti-pattern | Garde-fou |
|---|---|
| Valider implicitement un handoff existant | Le handoff (s'il en existe un en input) est traité comme **input à challenger** par P1 + P2 + P3, pas comme spec contractuelle. Phase 0 Discovery est exécutée même si un handoff est fourni. |
| Ajouter une règle parce qu'elle est « probablement utile » | P3 obligatoire : compteur d'incidents observables ou règle reportée |
| Dupliquer une règle déjà présente dans `zwd-context.md` ou un autre skill | P2 obligatoire : scan grep avant ajout, refactor par défaut |
| Étendre un `SKILL.md` de 30+ lignes sans audit éditorial | SKILL-A1 appliquée à chaque patch proposé |
| Court-circuiter Phase 0 Discovery même si « la demande est simple » | Discovery TOUJOURS exécutée ; peut être condensée mais jamais skippée |
| Produire un `handoff.md` non conforme à HANDOFF-FORMAT | Validation §4 (Validation avant merge) du document HANDOFF-FORMAT |
| Modifier un handoff finalisé d'une feature passée | Les handoffs sont **immuables** sauf correction d'erreur factuelle |

## Application de SKILL-A1

À chaque patch de `SKILL.md` proposé par ce skill :

1. Le patch est **scanné** pour mots-déclencheurs SKILL-A1 (« désormais », « ne…plus », « migré vers », etc.).
2. Toute phrase positive sur le triple filtre (Utilité × Permanence × Lieu) est **réécrite** ou **déplacée** (vers CHANGELOG, vers handoff, vers commit message).
3. Le patch final ne contient **que de l'état présent**.
4. Si l'opérateur insiste pour conserver une phrase d'évolution, elle va dans `CHANGELOG.md` (release notes) et non dans le `SKILL.md`.

## Wrapping du parent `bmad-module-builder`

Le parent BMad route sur keywords (`ideate` / `create` / `validate`). Notre wrapper :

| Étape | Action |
|---|---|
| Détection intent | Détecter les mots-clés zwd (« améliore », « ajoute », etc.) ; si match → activer zwd-module-builder, sinon déléguer au parent direct |
| Phase 0 Discovery | Toujours exécutée avant routage parent |
| Routage parent | Après Phase 0, invoquer le chemin parent IM / CM / VM avec la `discovery.md` comme contexte d'entrée |
| Override parent IM Phase 1 | Remplacer « brainstorming from scratch » par « brainstorming **dans le scope du module existant** » (le parent assume from-scratch — on contraint à evolution-of-existing) |
| Override parent CM « Read every SKILL.md » | Ajouter étape « Cross-reference avec parent skills BMad » pour détecter overlaps avant scaffolding |
| Override parent VM | Ajouter checks de conformité SKILL-A1 + HANDOFF-FORMAT |

## Notes de design

- **Skill non distribué** : `validate-module.ps1` retire ce skill de la check-list `$expectedSkills`. `build-zip.ps1` exclut ce dossier du zip de release. `module-help.csv` ne contient **pas** d'entrée pour `zwd-module-builder`.
- **Idempotent** : ré-exécution sans effet si Phase 0 Discovery déjà à jour pour la session courante.
- **Self-applied** : ce skill applique sa propre convention SKILL-A1 — son `SKILL.md` est conforme.
