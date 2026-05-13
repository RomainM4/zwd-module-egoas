---
title: 'Template architecture.md — livrable canonique architecture'
audience: 'egoas-agent-architecte — capability 1 Architecture design'
last_updated: '2026-04-30'
---

# Template `architecture.md`

Livrable de l'architecte en Phase A pour cas niv ≥ 3. Définit les choix de patterns, frontières architecturales, impact cross-composant, mitigation chiffrée, recommandations sprint pour le pm, self-checklist pour le gate readiness.

## Structure obligatoire

```markdown
# Architecture — {slug}

**Slug** : `{slug}`
**Architecte** : `egoas-agent-architecte`
**Branche** : `{branch-name}`
**Complexité** : {1-5}/5
**Date** : YYYY-MM-DD

---

## 0. Conformité aux décisions curées

Avant de produire cette architecture, j'ai consulté `_egoas/memory/curated/decisions.md`. Décisions à respecter :

| Décision curée | Anchor | Application au présent cas |
|---|---|---|
| {nom décision} | `curated/decisions.md#<anchor>` | {comment ce cas la respecte} |
| ... | ... | ... |

**Aucune décision curée n'est contredite par cette architecture.** (Si une décision serait contredite, refuser et remonter au master/opérateur — pas d'invention silencieuse.)

## 1. Scope architectural

| Dimension | Valeur |
|---|---|
| Branche | `{branch-name}` ({path workspace absolu}) |
| Frontière architecturale | {description selon les zones définies par le projet} |
| Composants touchés (build) | {liste} |
| Code partagé modifié | {OUI/NON} — voir §6 cross-impact |
| Dépendances tierces nouvelles | {Aucune / liste avec validation opérateur} |

⚠️ **Cross-composant rebuild** : (lister explicitement les composants à rebuilder + justification — règle non-négociable architecte *« recommande modif code partagé sans lister les composants impactés → violation »*).

## 2. Vue d'ensemble (architecture cible)

(Diagramme **ASCII art** préféré à Mermaid pour les schémas tactiques. Mermaid réservé aux complexités vraiment massives en niv 5.)

```
        ┌──────────────┐
        │  {composant} │
        └──────┬───────┘
               │
               ▼
        ┌──────────────┐
        │  {composant} │
        └──────────────┘
```

## 3. Décisions architecturales

(Une section par décision majeure. Pour **chaque** décision, structure obligatoire :)

### Décision N — {titre court}

(Description du choix retenu — quelle solution, où vit-elle, comment elle s'intègre.)

(Code canonique avec docstring complet si applicable.)

**Pourquoi ce choix ?**
(Justification courte 2-3 lignes.)

**Alternative écartée** : {alternative} — rejetée parce que {raison}.

(Pour les décisions avec impact perf, sécurité, ou risque : ajouter mitigation conditionnelle chiffrée — cf. §9.)

## 4. Convention identifiants / glossaire

Tableau des termes émergents non listés dans le glossaire workspace (`_egoas/docs/glossary.md` si présent). Validation opérateur requise avant intégration finale.

| Terme | Définition / traduction proposée | Usage |
|---|---|---|
| ... | ... | ... |

⚠️ **L'opérateur valide la table** avant l'intégration finale dans le glossaire.

## 5. Frontière architecturale

(Confirme strictement la frontière du §1. Aucune décision n'introduit un pattern interdit dans une zone du code — règle non-négociable architecte.)

| Zone | Style/Pattern actif | Référence |
|---|---|---|
| {zone 1} | {description} | (cas similaire / convention) |
| {zone 2} | ... | ... |

## 6. Impact cross-composant

| Composant | Impact | Build |
|---|---|---|
| {composant 1} | {description} | À rebuilder / Inchangé |
| {composant 2} | ... | ... |
| ... | ... | ... |

⚠️ Avant build final, **vérifier avec un grep** que la liste de composants impactés est exhaustive. Tâche pour le dev en **première story** d'epic.

## 7. Schéma de données (si applicable)

(Script DDL ou équivalent aligné PRD §6, avec convention nommage du projet.)

## 8. Diagramme de séquence (si applicable)

(ASCII art préféré.)

## 9. Risques techniques + plans de mitigation (architecture-level)

(Différents des risques R1-RN du PRD — orthogonaux, ciblés archi. Format AR-1 à AR-N.)

| ID | Risque | Mitigation chiffrée + plan B |
|---|---|---|
| AR-1 | {risque} | (mitigation V1) **Si seuil X dépassé** : {plan B chiffré}. **Si seuil Y dépassé** : retour Phase A `bmad-correct-course`. |
| ... | ... | ... |

(Toute mitigation a un **seuil chiffré** + un plan de fallback explicite.)

## 10. Recommandations sprint pour le pm

(Pattern de collaboration architecte → pm post-archi. Suggestions d'ajustements `sprint-status.yaml`.)

### 10.1 Stories à scinder

(Si l'extraction crée N nouveaux composants : 1 story par composant.)

### 10.2 Story manquante à ajouter

(Ex: story de vérification cross-composant avant développement, story de réserve si bench échoue, etc.)

### 10.3 Story de réserve à anticiper

(Ex: B.N placeholder = compilation pré-compilée si bench `NFR-01` échoue.)

### 10.4 Cross-dépendance / acceptance criteria à ajouter

(Ex: blocage de noms réservés à l'INSERT/UPDATE — à propager dans story DAO + UI.)

## 11. Build path

(Séquence ordonnée des builds par story avec dépendances. Référence systématique `_egoas/scripts/build_project.ps1` — canal recommandé `egoas-context.md §9`.)

| # | Story | Build cible | Dépend de |
|---|---|---|---|
| 1 | {story} | {composant} | — |
| ... | ... | ... | ... |

## 12. Implementation Readiness Gate — checklist architecte

Pour le gate `bmad-check-implementation-readiness` co-pm+architecte à l'issue de la Phase A :

- ✅ PRD couvre toutes les user stories nécessaires.
- ✅ Architecture définit les patterns pour chaque story.
- ✅ Dépendances cross-story sont documentées (`sprint-status.yaml`).
- ✅ Conventions projet respectées (nommage, encoding, frontières architecturales).
- ✅ Aucune décision curée contredite (cf. §0).
- ✅ Cross-composant impact listé (§6).
- ✅ Stratégie de bench/NFR figée (§9 + PRD §5).
- ✅ Mitigations risques documentées avec seuils chiffrés (§9).
- ⚠️ **À confirmer avec l'opérateur** avant Phase B :
  - {item 1}
  - {item 2}
  - ...

## 13. Version livrable

Cette architecture est **draft v1.0** prête pour le gate `bmad-check-implementation-readiness`. Si l'élicitation `bmad-advanced-elicitation` (gate suivant niv 5) remonte des éléments, je publie une v1.1 avant handoff Phase B.

---

## Action

🟡 **VALIDATION REQUISE** — {N points} avant gate readiness :

1. {item 1}
2. ...

Réponds point par point ou « tous OK » pour valider en bloc.
```
