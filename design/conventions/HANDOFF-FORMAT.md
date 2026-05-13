---
title: 'Convention HANDOFF-FORMAT — structure du document final de feature'
status: 'active'
last_updated: '2026-04-30'
applies_to: 'tous les fichiers `design/features/<feature>/handoff.md`'
---

# HANDOFF-FORMAT — document final de feature

## Statut du document

Un `handoff.md` est un **document final**. Il :

- Décrit l'**état finale** d'une feature après implémentation et release
- Sert de **référence** pour comprendre ce qui a été fait, **pourquoi**, et **comment**
- N'est **pas** un brouillon ouvert que les sessions futures modifient librement
- N'est **pas** une todo-list ni un plan en cours
- Est **versionné** dans git, immuable après release sauf correction d'erreur factuelle

Pendant l'implémentation, des fichiers de travail vivent à côté :

- `design/features/<feature>/discovery.md` — phase A (audit + reformulation, ≤ 80 lignes)
- `design/features/<feature>/plan.md` — phase B (plan challengé, ≤ 200 lignes)
- `design/features/<feature>/handoff.md` — phase C (document final consolidé)

À la release de la feature, **seul `handoff.md` est conservé** comme référence finale. `discovery.md` et `plan.md` peuvent être archivés ou supprimés (le commit history conserve la trace).

## Squelette obligatoire du `handoff.md`

```markdown
---
title: 'Handoff — <feature>'
audience: '<qui lit ce document, à quel moment>'
status: 'final — <version> released'
last_updated: 'YYYY-MM-DD'
related_branch: '<branch-name>'
related_release: 'v<X.Y.Z>'
---

# Handoff — <feature>

## §1 — Contexte et origine

Pourquoi cette feature a été lancée. Quel incident / besoin opérateur / décision a déclenché. **Validation empirique** : référencer les preuves observables (cas réel, audit workspace, journal incidents).

## §2 — ADN respecté

Tableau des contraintes zwd qui ont guidé le design (synchrone, opérateur-in-the-loop, containment, fail-open, etc.).

## §3 — Décisions de design (D1 à Dn)

Tableau `# | Décision | Valeur retenue | Rationale`. Chaque décision tracée.

## §4 — Mapping besoins → implémentation

Comment chaque règle / besoin a été couvert (ou pas — verdict empirique).

## §5 — Architecture cible

Arborescence + composants + contrats I/O. Décrit l'**état final**.

## §6 — Spec détaillée des composants

Section par composant livré. Spec **finale**, pas spec d'origine.

## §7 — Recette

Cas de test exécutés + résultats. Référence le commit qui passe la recette.

## §8 — Découpage des Tours

Chronologie des tours qui ont mené à la release. Court (qui a fait quoi quand).

## §9 — Hors scope

Items reportés à des versions ultérieures + justification empirique.

## §10 — Critères de succès

Checklist `[x]` cochée à la release.

## §11 — Leçons apprises

Liste numérotée de leçons à transposer aux features futures.

## §12 — Liens

- CHANGELOG entrée v<X.Y.Z>
- Commits clés
- Branche mergée
- Tag release
- GitHub release
```

## Sections optionnelles selon la feature

| Section | Quand l'ajouter | Numérotation suggérée |
|---|---|---|
| Token-budget runtime | Si la feature ajoute des hooks ou des injections de contexte | §17 (numéro libre) |
| Compatibilité cross-platform | Si la feature dépend de Python / shell / encoding | §4-bis |
| Migration / refactoring associé | Si la feature implique des modifications hors scope direct | §11-bis |
| Validation empirique détaillée | Si l'audit empirique a réduit / élargi le scope | §1-bis ou tableau dans §1 |

## Convention SKILL-A1 appliquée au handoff

Le handoff lui-même applique SKILL-A1 :

- **Présent uniquement** sur les sections §2 / §3 / §5 / §6 / §10 (état final)
- **Passé toléré** uniquement dans §1 (origine), §11 (leçons apprises), §12 (chronologie en §8 ok)
- Pas de « désormais », pas de « anciennement » dans les sections d'état

## Mots-déclencheurs spécifiques au handoff

| Mot | Action |
|---|---|
| « rc1 / rc2 / draft » | OK uniquement dans §8 (chronologie tours), interdit dans §3 / §5 / §6 |
| « TODO », « à faire » | Interdit dans le handoff final — vit dans plan.md ou roadmap.md |
| « probablement », « sans doute » | Interdit — un handoff final tranche, ne spécule pas |
| « peut-être », « éventuellement » | Idem |

## Validation avant merge

Avant le merge sur master de la branche feature, l'agent (ou le mainteneur) vérifie :

| # | Critère | Outil |
|---|---|---|
| 1 | Toutes sections §1 à §11 présentes | Lecture manuelle |
| 2 | Frontmatter `status: 'final'` + `last_updated` du jour | Lecture manuelle |
| 3 | Aucun mot-déclencheur SKILL-A1 dans §2-§6 | Grep |
| 4 | Aucun mot-déclencheur handoff (« TODO », « probablement », etc.) | Grep |
| 5 | Lien GitHub release valide dans §12 | Vérif manuelle après push |
| 6 | Tableau de validation empirique présent en §1 ou §1-bis | Lecture manuelle |
| 7 | Critères de succès §10 tous cochés `[x]` | Lecture manuelle |
