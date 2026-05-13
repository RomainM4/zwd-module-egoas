# design/ — système mémoire de développement du module zwd-module-egoas

Ce dossier contient **toute** la mémoire de conception du module `zwd-module-egoas`. Il est versionné dans git et constitue la source de vérité pour toute évolution future.

## Layout

| Élément | Rôle |
|---|---|
| [README.md](README.md) | Ce fichier — point d'entrée mainteneur |
| [conventions/](conventions/) | Règles de projet stables (SKILL-A1, HANDOFF-FORMAT, FEATURE-PIPELINE, DEV-MEMORY-LAYOUT) — héritées de `zwd-module` |
| [decisions-journal.md](decisions-journal.md) | Journal chronologique append-only des décisions atomiques |
| [maintenance-guide.md](maintenance-guide.md) | Procédures opérationnelles (cycle de release, bumping, etc.) |
| [roadmap.md](roadmap.md) | Forward-looking : now / next / later / parking-lot |
| [foundation/](foundation/) | Construction initiale (frozen historical) — `initial-plan.md` + tours d'origine |
| [features/](features/) | Une feature = un dossier `<slug>/` avec pipeline `discovery.md` → `plan.md` → `handoff.md` |

## Reprise de contexte mainteneur

Quand tu ouvres Claude Code dans `c:\dev\zwd-module-egoas`, lire dans cet ordre :

1. Ce fichier (layout + cycle)
2. [conventions/DEV-MEMORY-LAYOUT.md](conventions/DEV-MEMORY-LAYOUT.md) — la meta-convention sur ce dossier lui-même
3. [conventions/FEATURE-PIPELINE.md](conventions/FEATURE-PIPELINE.md) — pipeline A→B→C
4. [decisions-journal.md](decisions-journal.md) — état des décisions
5. [roadmap.md](roadmap.md) — ce qui est planifié
6. [maintenance-guide.md](maintenance-guide.md) — procédures opérationnelles

Une fois imprégné, ouvrir une feature avec `/zwd-module-builder <demande>` (skill interne au repo, non déployé dans les workspaces).

## Cycle d'évolution (résumé)

1. **Phase A — Discovery** : audit P1/P2/P3 + reformulation → `features/<slug>/discovery.md`
2. **Phase B — Plan** : challenge empirique + scope MVH → `features/<slug>/plan.md`
3. **Phase C — Implémentation** : tours numérotés → `features/<slug>/handoff.md` (final, immuable)
4. **Release** : commit + merge + tag SemVer + GitHub release zip
5. **Decisions-journal** : entrée chronologique de la décision majeure prise
6. **Roadmap** : retirer l'item livré, ajouter les hors-scope reportés

Détails complets dans [conventions/FEATURE-PIPELINE.md](conventions/FEATURE-PIPELINE.md).
