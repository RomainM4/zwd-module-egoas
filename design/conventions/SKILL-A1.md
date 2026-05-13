---
title: 'Convention SKILL-A1 — État, pas évolution'
status: 'active'
last_updated: '2026-04-30'
applies_to: 'tous les SKILL.md du module zwd-module et tous les fichiers de référence chargés par les skills'
---

# SKILL-A1 — État, pas évolution

## La règle

Un `SKILL.md` décrit ce que le skill **fait au présent**. Il **ne mentionne pas** :

- Ce qu'il faisait avant
- Ce qu'il faisait dans une version précédente
- Ce qui a été déplacé ailleurs
- Comment une responsabilité a migré

Ces traces vivent dans `CHANGELOG.md` (release notes), dans les commits de modification, dans `design/features/<feature>/` (handoffs de feature) et dans `design/decisions-journal.md`.

## Triple filtre avant ajout d'une phrase

Avant d'ajouter une phrase à un `SKILL.md` (ou tout fichier chargé par un skill), passer 3 filtres :

| Filtre | Question | Si non → |
|---|---|---|
| **Utilité** | Cette info change-t-elle le comportement du LLM ou la compréhension du collègue qui lit pour la 1ère fois ? | Drop |
| **Permanence** | Cette info sera-t-elle vraie dans 6 mois ? | Drop ou réécrire en intemporel |
| **Lieu** | Est-ce le bon endroit ? (vs CHANGELOG, decisions-journal, handoff) | Déplacer |

Test rapide : *si je supprime cette phrase, est-ce qu'un nouveau lecteur du skill comprend toujours quoi faire ?* Si oui → la phrase est inutile.

## Exemples

### ❌ Anti-pattern

```markdown
- **Étape 2 (charge paresseuse mémoire)** — en plus de `index.md`, je lis `cure-log.md`.

Le rappel de curation mémoire est désormais assuré par le hook runtime
`memory-cure-reminder.py` (SessionStart, systématique). L'agent ne porte
plus le banner conditionnel manuel.
```

Échoue le filtre Utilité (un nouveau lecteur n'a pas besoin de savoir ce qui était fait avant), Permanence (« désormais » + « ne porte plus » deviennent orphelins en quelques versions), Lieu (cette info appartient au CHANGELOG).

### ✅ Conforme

```markdown
- **Étape 2 (charge paresseuse mémoire)** — en plus de `index.md`, je lis `cure-log.md`.
```

(Phrase silencieuse sur le hook : le hook fait son travail à part, le skill décrit ce que **lui** fait. Si quelqu'un veut connaître l'écosystème de rappels, il lit `_zwd/hooks/README.md`.)

### ❌ Anti-pattern

```markdown
- **`/zwd-memory-cure`** — curation hebdomadaire ; ancienne fréquence
  bi-mensuelle abandonnée en v0.2.0.
```

Échoue Utilité + Permanence + Lieu.

### ✅ Conforme

```markdown
- **`/zwd-memory-cure`** — curation hebdomadaire (vendredi).
```

## Mots-déclencheurs à éviter dans les `SKILL.md`

Quand l'un de ces mots apparaît dans un `SKILL.md`, c'est un **signal fort** que la phrase échoue probablement le triple filtre :

- « désormais », « à présent »
- « anciennement », « avant »
- « ne… plus », « cesse de »
- « migré vers », « déplacé dans »
- « remplacé par »
- « depuis la version », « depuis v0.X »
- « historiquement »

Présence d'un de ces mots → relecture obligatoire avec le triple filtre.

## Application

| Skill / fichier | Validation | Action si violation |
|---|---|---|
| Tous `dist/skills/*/SKILL.md` | À chaque édition | Réécrire en intemporel ou déplacer vers CHANGELOG |
| `dist/skills/zwd-setup/assets/zwd-context.md` | À chaque édition | Idem (cf. exception : `## Historique des versions` dédié au bas du fichier) |
| `dist/skills/zwd-setup/assets/docs/*.md` (charge paresseuse) | À chaque édition | Idem |
| `_zwd/hooks/README.md` (déployé au workspace) | À chaque édition | Idem |

`zwd-module-builder` (skill interne) **applique et fait appliquer** cette convention sur tout patch de `SKILL.md` qu'il propose. Si un patch introduit une phrase qui échoue le triple filtre, l'agent refuse le patch et propose la version épurée.

## Pourquoi cette règle

Sans elle, à chaque évolution du module, des phrases de migration s'accumulent dans les `SKILL.md`. En 6 mois sur l'ensemble des skills du module, c'est plusieurs centaines de lignes de dette éditoriale qui :

1. Sont chargées dans le contexte LLM à chaque invocation du skill (coût tokens)
2. Confondent les nouveaux lecteurs (« pourquoi me dire ce qui n'est plus ? »)
3. Deviennent fausses sans signal (l'info migre encore, la phrase reste)

La discipline éditoriale est la **mémoire saine** du module.
