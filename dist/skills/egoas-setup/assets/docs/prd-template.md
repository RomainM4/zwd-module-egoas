---
title: 'Template PRD.md — livrable canonique product requirements pm'
audience: 'egoas-agent-pm — capability 2 PRD creation'
last_updated: '2026-04-30'
---

# Template `PRD.md`

Livrable produit par le pm en Phase A pour cas niv ≥ 3. Tranche les questions ouvertes de l'analyste, définit les exigences testables, le périmètre V1, le backlog explicite.

## Structure obligatoire

```markdown
# PRD — {slug}

**Slug** : `{slug}`
**pm** : `egoas-agent-pm`
**Version** : 1.0 (draft, pending architecte + advanced-elicitation si niv ≥ 4)
**Branche** : `{branch-name}`

---

## 0. Conformité aux décisions curées

Tableau identique au case-brief.md §0 — le pm re-vérifie qu'aucune décision curée n'est contredite par les choix tranchés ci-après.

| Anchor curated | Application au présent PRD |
|---|---|
| `curated/decisions.md#<anchor>` | (description) |
| ... | ... |

## 0bis. Validation des hypothèses analyste

Pour **chaque** hypothèse H1...HN du `case-brief.md §6`, le pm produit un statut explicite :

| # | Hypothèse analyste | Statut pm | Notes |
|---|---|---|---|
| H1 | {résumé hypothèse analyste} | ✅ Validée / ⚠️ Validée partiellement / ❌ Rejetée | (justification courte, lien vers section PRD si applicable) |
| H2 | ... | ... | ... |
| ... | ... | ... | ... |

## 0ter. Tranchage des questions ouvertes analyste (Q1-QN)

Pour **chaque** question Q1...QN du `case-brief.md §5`, le pm tranche :

| # | Question | Décision pm | Justification courte |
|---|---|---|---|
| Q1 | {résumé question} | {décision} | {pourquoi} |
| ... | ... | ... | ... |

(Si le pm **dévie ou reformule** la convergence analyste — par exemple, éclate les axes en sous-axes plus granulaires — il **trace explicitement** le delta dans cette section ou en début de §2 PRD. Pas de saut silencieux entre analyste et pm.)

## 1. Vision

(2-4 lignes — vision produit en termes utilisateur final.)

## 2. Modèle fonctionnel V1 (axes / fonctionnalités)

(Liste fermée des axes paramétrables / fonctionnalités V1, **scope-locked**. Tableau format axe + domaine V1 + défaut.)

## 3. Exigences fonctionnelles côté {composant 1}

| ID | Exigence | Testable par |
|---|---|---|
| FR-XXX-01 | {exigence} | {méthode de vérification} |
| ... | ... | ... |

(Toute exigence est **testable** — règle non-négociable pm. Pas d'exigence molle. Si l'exigence est non-fonctionnelle → §5 NFR.)

## 4. Exigences fonctionnelles côté {composant 2}

(Même structure, composant distinct si pipeline cross-composant.)

## 5. Exigences non-fonctionnelles (NFR)

| ID | Exigence | Testable par |
|---|---|---|
| NFR-01 | {exigence chiffrée} | {méthode de vérification} |
| ... | ... | ... |

(NFR **chiffrées** systématiquement : perf ±X%, mémoire fuite oui/non, concurrence N requêtes simultanées, encoding, etc.)

## 6. Modèle de données (si applicable)

(Schéma table + colonnes + contraintes + index. Cohérence avec conventions existantes — citer les structures similaires de référence.)

## 7. Out-of-scope V1

(Liste explicite de ce qui est **hors-périmètre** V1 : features reportées au backlog, transformations interdites, axes non-paramétrables. Format checkbox markdown pour suivi backlog.)

- [ ] {item out-of-scope}
- [ ] ...

## 8. Risques V1 (rappel analyste + adressage PRD)

| ID | Risque (de l'analyste) | Adressage PRD |
|---|---|---|
| R1 | {résumé risque analyste} | {comment le PRD le traite} |
| ... | ... | ... |

## 9. Dépendances entre exigences

(Section qui identifie les blocages d'exécution **avant** Phase B. Évite les surprises de séquencement. À utiliser par `bmad-sprint-planning` pour ordonner les stories.)

- FR-XXX-06 **dépend de** FR-YYY-08 (donc Epic Y doit livrer FR-YYY-08 **avant** que FR-XXX-06 soit testable)
- ...

## 10. Découpage epics (préview — détail dans `epics/`)

(Aperçu 1-2 lignes par epic + ordre d'exécution justifié.)

---

## Action

🟢 **GO** — handoff architecte pour `architecture.md` (si niv ≥ 3).

🟡 **VALIDATION REQUISE** — {N points opérateur avant architecte} :

1. {point 1}
2. ...

Réponds point par point ou « tous OK ».
```
