---
title: 'Template case-brief.md — livrable canonique de first-discovery analyste'
audience: 'egoas-agent-analyste — capability 6 Case brief'
last_updated: '2026-04-30'
---

# Template `case-brief.md`

Livrable principal de l'analyste en Phase A. Posé après lecture `intake-master.md` + recherche historique 4 niveaux. Lu en aval par pm (PRD), architecte (architecture), dev (Phase B), recetteur (Phase C), archiviste (final.md).

## Structure obligatoire

```markdown
# Case-brief — {slug}

**Slug** : `{YYYY-MM-DD_descriptor}`
**Branche** : `{branch-name}`
**Composant cible** : `{composant}`
**Complexité** : {1-5}/5
**Analyste** : `egoas-agent-analyste`

---

## 0. Conformité aux décisions curées

Avant d'instruire ce cas, j'ai consulté `_egoas/memory/index.md` puis `_egoas/memory/curated/<file>.md` selon mots-clés du scope. Décisions/idiomes/bugfixes pertinents :

| Anchor curated | Application au présent cas |
|---|---|
| `curated/decisions.md#<anchor>` | (description de l'application) |
| `curated/idioms.md#<anchor>` | ... |
| `curated/bugfixes.md#<anchor>` | ... |

(Si aucune décision curée pertinente : section *« Aucune entrée curated existante n'est applicable. Curiosité active pendant la session. »* — pas d'invention.)

## 1. Demande opérateur (reformulée)

(2-5 lignes — la demande reformulée en termes techniques projet + livrables attendus Phase A.)

## 2. Contraintes opérateur (rappel intake master)

| Contrainte | Valeur |
|---|---|
| Ticket | {...} |
| Rétrocompatibilité | {...} |
| Format de données | {...} |
| Maquette UI | {...} |

## 3. Inventaire de l'existant

### 3.1 Où vit le code/structure concerné(e) ?

Liste **concrète** des fichiers/composants existants impactés. Pas d'approximation — règle non-négociable analyste *« je ne suppose jamais sans le dire »*.

| Fichier | Rôle | Lignes | Lien |
|---|---|---|---|
| {path1} | {rôle} | {nb} | [{path1}](../../../{path1}) |
| ... | ... | ... | ... |

(Tous les chemins cités vers le workspace sont des **liens markdown relatifs** — règle J3 §10 de `egoas-context.md`.)

### 3.2 Format/comportement actuel observé

(Exemples concrets : code, JSON, comportement utilisateur, messages d'erreur. Toujours observé dans le code, jamais supposé.)

### 3.3 Particularités notables (axes potentiels de variation)

Liste des points techniques précis avec **flag ⚠️** sur les choix inhabituels qui mériteraient discussion en Phase A.

## 4. Réponses aux questions ouvertes (intake master)

L'analyste répond une à une aux questions du master dans [`intake-master.md §6 Notes pour l'analyste`](intake-master.md). Format tableau :

| Question master | Réponse analyste |
|---|---|
| Q1 — {question} | {réponse + flag ⚠️ HYPOTHÈSE si incertain} |
| ... | ... |

## 5. Questions résiduelles à arbitrer en Phase A

(L'analyste ne tranche pas, il expose. pm / architecte / opérateur trancheront. Format : Q1 → Q8, chacune avec contexte + recommandation analyste + alternatives.)

**Q1 — {titre court}**

(Description + recommandation analyste + alternatives + lien vers brainstorming si applicable.)

## 6. Hypothèses marquées (à valider Phase A) — règle non-négociable analyste

| # | Hypothèse | Question ouverte / validation requise |
|---|---|---|
| H1 | {hypothèse} | {validation attendue} |
| H2 | {hypothèse} | {validation attendue} |
| ... | ... | ... |

(Toute hypothèse posée pour avancer est explicitement marquée `⚠️ HYPOTHÈSE` dans le texte aval, avec la question ouverte associée.)

## 7. Historique similaires

(Recherche historique 4 niveaux appliquée — cf. `egoas-context.md §12`. Cités avec dates et liens vers `final.md` quand disponibles.)

- **{cas similaire 1}** ({date}) — [final.md](path) — résumé 1 ligne. Pertinence : {ce qu'on en apprend}.
- ...

(Si rien de pertinent : *« Pas de précédent trouvé en mémoire pour ce type de cas. »* — note honnête.)

## 8. Recommandation analyste (livrable de transition au pm)

(Suggestion d'orchestration aval : niveau de pipeline à dérouler, agents à invoquer dans quel ordre, points d'attention pour pm / architecte / dev. **L'analyste ne décide pas** — il propose. master / opérateur tranchent.)

## 9. Estimation budget contexte

(Pour aider master §Context budget monitoring si statusLine actif :
- Phase A complète restante : ~{X-Y}k tokens estimés
- Cumulé Phase A à la fin : ~{X-Y}k tokens / budget {Z}k → ~{N%} consommé
- Verdict : sain pour basculer en Phase B / split conseillé / déjà critique)

## 10. Curated consultés

Liste des anchors `curated/<file>.md#<anchor>` lus pendant cette session avec résumé 1 ligne chacun. Trace pour audit + détection des conventions manquantes.

| Anchor | Résumé |
|---|---|
| `curated/idioms.md#<anchor>` | {résumé 1 l.} |
| ... | ... |

(Si convention pertinente non trouvée dans curated → ligne `[analyste][propose-curated:idioms] <anchor-proposé>: <description>` dans le `daily/` du jour.)

---

## Action

🟢 **GO** — handoff pm. Livrables produits : `case-brief.md` + (si applicable) `brainstorming-notes.md`, `tech-research.md`, `domain-research.md`, `project-context.md`.

🟡 **VALIDATION REQUISE** — {N points opérateur avant handoff pm} :

1. {point 1}
2. ...

Réponds point par point ou « tous OK ».
```
