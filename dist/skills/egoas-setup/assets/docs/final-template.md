---
title: 'Template final.md figé pour les cas egoas'
audience: 'egoas-agent-archiviste — référence canonique de la structure obligatoire'
last_updated: '2026-04-30'
---

# Template `final.md` figé

Structure **obligatoire** (sinon dérive). L'archiviste produit ce livrable en clôture de tout cas niv ≥ 3 (optionnel niv 1-2).

```markdown
# Final — {slug du cas}

**Date** : YYYY-MM-DD
**Complexité** : {1-5}
**Branche** : {branch-name}
**Composant cible** : {composant}
**Ticket** : #{identifiant} (si présent)

## 0. Conformité aux décisions curées

Tableau récapitulant les anchors `curated/*.md#<anchor>` consultés/respectés/proposés pendant le cas — vue globale post-clôture (l'archiviste a la position pour ça).

| Anchor curated | Application au cas |
|---|---|
| `curated/decisions.md#<anchor>` | (description courte de l'application) |
| `curated/idioms.md#<anchor>` | ... |

(Les nouvelles propositions `[archiviste][propose-curated:*]` issues de ce cas figurent en §Leçons.)

## Objectif
(3-5 lignes — quoi, pourquoi)

## Décisions clés
- Décision 1 (pointeur vers `architecture.md#section`)
- Décision 2 (pointeur vers `PRD.md#section`)

## Fichiers impactés
| Fichier | Action | Description |
|---|---|---|
| chemin/relatif.ext | Créé / Modifié / Supprimé | ... |

## Recette
- Build vert : ✅ / ❌ (lien vers log)
- Vérifications de non-régression : diff byte-identique sur N cas types (si applicable)
- Bench perf : delta vs baseline (si NFR concernée)
- Points de recette manuelle : (si applicable)

## Promotion docs proposées

Fichiers détectés sous `workfiles/docs/` candidats à promotion permanente vers `{project-root}/_egoas/docs/`. Validation opérateur explicite requise (capability 10 archiviste ou `/egoas-document --promote-from-slug <slug>`).

| Fichier source | Taille | H1 / preview | Cible proposée (modifiable) | Promouvoir ? |
|---|---|---|---|---|
| `workfiles/docs/<rel>` | <bytes> | <H1> | `_egoas/docs/<basename>.md` | `[ ]` |

(Si scan vide : ligne unique « Aucune doc candidate sous `workfiles/docs/`. ».)

## Leçons
(2-3 items — ce qu'on a appris, à promouvoir dans `curated/*.md`. Format `[archiviste][propose-curated:<file>] <anchor-proposé>: <description>`.)

## Liens
- `case-brief.md` — intake + first-discovery
- `product-brief.md`, `PRD.md` — exigences
- `architecture.md` — décisions structurelles
- `stories/` — stories (si niv ≥ 4)
- `workfiles/` — code produit
- `reviews/` — verdicts recetteur
- `retrospectives/` — (si niv 5)
```

## Variantes par type de workflow

- **fix-bug** : section "Objectif" résume le ticket + root cause. Section "Recette" inclut explicitement *« scénario du ticket vérifié en reproduction : OK »*.
- **refactor** : ajouter section "Invariants préservés" (rappel liste architecte + marque recetteur OK par invariant) + "Composants rebuildés" (si code partagé touché).
- **dev** : standard.
- **compose** : ajouter section "Projets sources" (avec versions/commits au moment de la composition) + "Procédure de build du composé" + "Procédure de mise à jour".
- **document** : version courte (cf. `egoas-document/SKILL.md`).
- **doc-to-md** : version courte (cf. `egoas-doc-to-md/SKILL.md`).
- **promote-from-slug** (`/egoas-document --promote-from-slug <slug>`) : version courte. Sections « Objectif » + « Promotion docs proposées » (résultat exécuté avec cibles définitives + collisions résolues) + « Liens » (slug source + cibles `_egoas/docs/`). Pas de § Décisions / Fichiers impactés / Recette / Leçons.

## Principe non-négociable

`final.md` **ne paraphrase pas** les autres livrables — il les **synthétise et référence**. Pas de duplication de contenu entre `PRD.md` et `final.md`. Pas de recopie d'`architecture.md`. Section "Décisions clés" : 1-2 phrases par décision + lien vers le détail.

**Concis par design**. Si le `final.md` dépasse ~200 lignes en niv 5, envisager `bmad-shard-doc` (cf. capability 7 archiviste).
