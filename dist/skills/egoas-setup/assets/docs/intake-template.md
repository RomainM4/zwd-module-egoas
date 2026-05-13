---
title: 'Template intake-master.md — livrable canonique d''intake'
audience: 'egoas-agent-sitia — capability 1 Intake + Complexity rating + Routage Phase A'
last_updated: '2026-04-30'
---

# Template `intake-master.md`

Livrable produit par le master en début de cas, **avant** invocation de l'analyste. Matérialise les capabilities 1+2+3 du brief master (Intake + Complexity rating + First-discovery routing) au lieu de les laisser dans le transcript volatile.

**Pourquoi un livrable formel** : §0-bis (livrables vs transcript) — toute info structurante doit vivre dans un livrable, pas dans la conversation. Permet `/egoas-continue` post-crash + audit + restitution opérateur.

## Structure obligatoire

```markdown
# Intake master — {slug}

**Date intake** : YYYY-MM-DD
**Opérateur** : {nom}
**Branche** : {branch-name}
**Composant cible** : {composant}
**Complexité** : {1-5}/5 (validée indépendamment)

## 1. Demande reformulée

(2-5 lignes — la demande opérateur reformulée en termes techniques avec ancrage projet. Inclure les éventuelles **clarifications utiles** que le master ajoute à son cadrage initial.)

## 2. Sortie attendue cette session

(Phase A complète uniquement / Phase A+B / Phase A+B+C / juste Phase A intake. Préciser ce que la session courante doit produire avant rendu opérateur.)

## 3. Contraintes opérateur

| Contrainte | Valeur |
|---|---|
| Ticket | {identifiant ou « Aucun »} |
| Rétrocompatibilité | {Oui / Non requise / Partielle — préciser} |
| Format de données | {JSON / XML / mixte / N/A} |
| Maquette UI | {Fournie / Aucune — l'analyste cadre} |
| Autres contraintes | {liste} |

## 4. Contexte branche (rappel mémoire)

(Recherche historique appliquée selon `egoas-context.md §12` :
- claude-mem `timeline` + `smart_search` sur les cas récents de cette branche
- `_egoas/memory/index.md` lookup ciblé selon mots-clés du scope
- Cas actifs `egoas-court/`

Lister les 2-5 cas/refactors/bugfixes pertinents avec liens markdown vers leurs `final.md` ou `case-brief.md` si disponibles.)

## 5. Routage Phase A décidé

(Selon §P Pipeline standard A-B-C — table niveau-par-niveau :)

| Étape | Agent | Livrable attendu |
|---|---|---|
| 1 | analyste (`egoas-agent-analyste`) | `case-brief.md` + research si niv ≥ 4 |
| 2 | pm (`egoas-agent-pm`) | `product-brief.md` (+ `PRD.md` si niv ≥ 3 + epics/stories si niv ≥ 4) |
| 3 | architecte (`egoas-agent-architecte`) | `architecture.md` (si niv ≥ 3) |
| 4 | Gate `bmad-check-implementation-readiness` | (co-pm+architecte, niv ≥ 4) |
| 5 | Gate `bmad-advanced-elicitation` | (auto si complexité ≥ `complexity_auto_elicitation_threshold`, défaut 4) |
| 6 | Restitution opérateur | (selon `egoas-context.md §R`) → décision engager Phase B ou remanier |

## 6. Notes pour l'analyste

(Questions ouvertes que le master pose à l'analyste pour la first-discovery — typiquement 5-10 questions concrètes. L'analyste y répondra dans `case-brief.md §Réponses aux questions ouvertes (intake master)`.)

- Q1 — {question 1}
- Q2 — {question 2}
- ...

## 7. Checklist handoff master → architecte (livraison Phase A)

(Si niv ≥ 3, anticiper les éléments attendus dans `architecture.md` pour le gate readiness. Liste à adapter au cas.)

1. {élément 1}
2. {élément 2}
3. ...

(Si niv ≤ 2, cette section est omise — l'architecte n'est pas invoqué.)

---

## Action

🟢 **GO** — j'invoque l'analyste via `Skill(skill="egoas-agent-analyste")` avec ce slug en input.
```

## Notes d'usage

- **Génération automatique** : le master produit ce livrable comme **première écriture** du cas, **avant** initialisation `state.yaml`. Le `state.yaml.intake` peut référencer le fichier produit.
- **Mise à jour** : ce livrable est **figé** après production initiale. Si le master doit re-cadrer (ex: opérateur précise après-coup), il ajoute un *« Update YYYY-MM-DD HH:MM »* en fin de fichier (append-only par nature — règle d'or §0-bis).
- **Référencement aval** : l'analyste cite `intake-master.md` dans son `case-brief.md §Réponses aux questions ouvertes`. Le pm peut citer pour le `product-brief.md`. L'architecte peut citer pour la checklist handoff §7.
