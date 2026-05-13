# features/ — évolutions feature-par-feature

Ce dossier contient une feature par sous-dossier. Chaque feature suit le pipeline A→B→C documenté dans [../conventions/FEATURE-PIPELINE.md](../conventions/FEATURE-PIPELINE.md).

## Nommage

Un slug feature : `<verbe-court>-<sujet>` ou `<sujet>-<qualificatif>`. Exemples :
- `add-zwd-installer`
- `refactor-memory-cure-pipeline`
- `fix-hook-paths-portable`
- `memory-staleness-tracker`

Pas de date dans le slug (la chronologie vit dans le `git log` et `decisions-journal.md`).

## Contenu obligatoire

| Fichier | Phase | Statut |
|---|---|---|
| `discovery.md` | A — Discovery | ≤ 80 lignes, créé en début de feature |
| `plan.md` | B — Plan | ≤ 200 lignes, créé après validation discovery |
| `handoff.md` | C — Implémentation | Final, immuable, créé après merge release |

Squelette détaillé dans [../conventions/HANDOFF-FORMAT.md](../conventions/HANDOFF-FORMAT.md).

## Contenu optionnel

| Élément | Usage |
|---|---|
| `work/` | Scratch de session (non commité par défaut, cf. `.gitignore`) |
| `analysis.md`, `research.md`, `synthesis.md` | Phases d'audit étendues si feature complexe (audit prospectif, recherche de littérature, synthèse multi-options) |

## Cycle de vie d'une feature

1. **Création** : `mkdir design/features/<slug>` puis Phase A.
2. **En cours** : `discovery.md` + `plan.md` se remplissent.
3. **Mergée + taguée** : `handoff.md` final, immuable.
4. **Archivage** : pas de suppression. Le dossier reste comme trace historique.

Si une feature est abandonnée, ajouter `status: 'abandoned'` dans le frontmatter du dernier fichier produit, avec une ligne de rationale. Ne pas supprimer le dossier.
