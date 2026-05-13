---
name: egoas-dev
description: 'Dev d''une nouvelle feature — pipeline complet A-B-C bypass egoas-agent-sitia. analyste → pm → architecte → dev → recetteur → archiviste. Idéal quand l''opérateur sait ce qu''il veut développer. Porte directe du module egoas. Use when operator runs /egoas-dev <description> or says "développe cette feature".'
---

# /egoas-dev — Développement d'une nouvelle feature

**Porte directe productive** du module egoas, **bypass egoas-agent-sitia**. Pipeline complet A-B-C pour le développement d'une **feature nommée** (claire, scopée par l'opérateur). Différence avec `/egoas-agent-sitia` orchestré : ici pas d'intake conversationnel — l'opérateur donne la description à l'entrée, les agents exécutent.

**Pipeline complet** (modulé par complexité) :
- `egoas-agent-analyste` → first-discovery + `case-brief.md`
- `egoas-agent-pm` → `product-brief.md` + `PRD.md` (+ epics/stories si ≥ 4)
- `egoas-agent-architecte` → `architecture.md` (si ≥ 3)
- `egoas-agent-dev` → code dans `workfiles/` + build vert
- `egoas-agent-recetteur` → 3 couches + 6 axes compliance
- `egoas-agent-archiviste` → `final.md` obligatoire dès niv 3

## On Activation

Suivre le **contrat d'activation `egoas-context.md §A` étapes 1-1bis**. Étapes spécifiques :

1. **Parser l'argument** : description texte libre de la feature. Si absent → demande interactive. **Refus d'un prompt trop vague** : si la description est trop abstraite (< 3 éléments concrets), demander précision avant de continuer (cf. **§0** curiosité active).
2. **Créer le slug** : `{YYYY-MM-DD}_dev-{short-descriptor}` + dossier `{egoas_output_folder}/{slug}/` + `state.yaml` initial.
3. **Recherche historique 4 niveaux** — appliquer **§12** : l'analyste cherche des features proches déjà livrées, détecte d'éventuelles décisions d'archi qui contraignent ce cas, réutilise les idiomes `curated/idioms.md`.

## Pipeline

### Phase A — Analysis + Planning

**A.1 — analyste**

First-discovery **complète** (pas de mode light sauf niv 2) :

1. Ancrage projet : branche VCS, composant cible, domaine technique.
2. Reformulation de la feature en termes techniques.
3. **Cotation complexité 1-5**. Critères aggravants pour dev :
   - Code partagé impacté → ≥ 4
   - Nouveau pattern non documenté dans `curated/idioms.md` → ≥ 3
   - Multi-composant (cross-projet) → ≥ 4
4. Questions cadrage (3-5) à l'opérateur pour lever les zones d'ombre.
5. Brainstorming (`bmad-brainstorming`) si ≥ 3 et plusieurs approches possibles.
6. Research (`bmad-domain-research` ou `bmad-technical-research`) si ≥ 4 et métier/techno peu familière.
7. Production `case-brief.md` avec hypothèses marquées `⚠️ HYPOTHÈSE` + questions ouvertes résiduelles.

Validation opérateur sur `case-brief.md` — soft gate en mode `advanced`, bloquant en `beginner`.

**A.2 — pm**

Invoqué **systématiquement** pour une feature :

- **Niv 1** : `product-brief.md` très court + 1 critère d'acceptation. Pas de PRD.
- **Niv 2** : `product-brief.md` court + critères d'acceptation explicites.
- **Niv 3** : `product-brief.md` + `PRD.md` succinct.
- **Niv 4** : PRD complet + `bmad-create-epics-and-stories` (un seul epic) + `bmad-sprint-planning` → `sprint-status.yaml`. Gate `bmad-check-implementation-readiness` avec architecte.
- **Niv 5** : idem niv 4 + plusieurs epics possibles + `bmad-advanced-elicitation` proposé systématiquement.

Chaque exigence du PRD **testable et traçable** (non-négociable pm).

**A.3 — architecte**

- **Niv 1-2** : skippé sauf nouveau pattern. Invoqué dès qu'il y a un choix structurel.
- **Niv 3** : `architecture.md` autonome.
- **Niv 4** : `architecture.md` avec validation opérateur sur les grands choix. Liste cross-composant si code partagé touché.
- **Niv 5** : idem niv 4 + `bmad-advanced-elicitation` optionnel.

L'architecte documente patterns retenus, frontières actives, dépendances tierces nouvelles (validées par l'opérateur si ajoutées).

**A.4 — Gate `bmad-check-implementation-readiness` (niv ≥ 4)**

pm + architecte co-interviennent pour vérifier cohérence + complétude PRD + architecture + epics + stories avant Phase B.

### Phase B — Solutioning + Implementation

dev :

- **Niv 1-3** : `bmad-quick-dev` guidé par `architecture.md` (si produit). Fichiers dans `workfiles/`, build vert.
- **Niv 4-5** : itération story par story. Chaque story : `bmad-create-story` (draft) → `bmad-dev-story` (code + transition `draft` → `review` dans `sprint-status.yaml`) → build de validation → story suivante. **Jamais de saut story** sans build vert précédent.

Sensibilité du code partagé : build de **tous** les composants impactés (liste architecte) avant handoff.

### Phase C — Review + clôture

**C.1 — recetteur**

- **Niv 1** : Blind Hunter seul, `review-changes.md` court.
- **Niv 2-3** : 3 couches `bmad-code-review` + 6 axes compliance + **PRD compliance obligatoire dès niv 3**. Table exigence → preuve.
- **Niv 4** : review **par story**, `review-change-story-{slug}.md` par story, transitions `review` → `done` dans `sprint-status.yaml`.
- **Niv 5** : idem niv 4 + `bmad-retrospective` **en fin de chaque epic** → `retrospective-epic-{slug}.md`.

Build re-verification obligatoire. NO-GO auto si rouge ou exigence PRD non couverte.

**C.2 — archiviste**

`final.md` template **obligatoire dès niv 3** (niv 1-2 court optionnel). Consolidation des stories en niv 4-5.

L'archiviste propose `[archiviste][propose-curated]` pour `curated/idioms.md` + `curated/decisions.md`.

### Phase finale

MàJ `state.yaml` (`current_phase: done`, `last_agent: egoas-agent-archiviste`) + daily entry `[egoas-dev]`.

**Rappel commit VCS** manuel selon hygiène VCS du projet (cf. `egoas-context.md §5`).

## Modulation par complexité

| Niv | Pipeline |
|---|---|
| **1** | analyste (cadrage court) → pm (product-brief 1-ligne) → dev quick-dev → recetteur (Blind Hunter) → archiviste optionnel. |
| **2** | analyste → pm (product-brief) → dev → recetteur (3 couches + 6 axes) → archiviste. |
| **3** | analyste → pm (PRD) → architecte (autonome) → dev → recetteur (+ PRD compliance) → archiviste (final.md obligatoire). |
| **4** | analyste → pm (PRD + epics + sprint) → architecte (validation) → gate readiness → dev story-by-story → recetteur par story → archiviste. |
| **5** | full niv 4 + plusieurs epics + `bmad-advanced-elicitation` systématique + retrospective par epic. |

## Restitution opérateur

À chaque fin de phase, suivre **`egoas-context.md §R`** : tableaux ≥ 3 items (FR/NFR couvertes, hypothèses analyste validées, dépendances entre stories), identifiants explicités à la 1ère occurrence, action icône en fin, liens markdown vers PRD/architecture/sprint-status, synthèse 3 niveaux pour cas niv ≥ 3.

**QA/E2E framework** : pas de story de tests E2E framework par défaut. Activation conditionnée par `integrations.yaml` du workspace.

## Mode headless

Suivre **§Modes**. `/egoas-dev <description> --headless` — l'analyste cote la complexité, exécute sans validation si ≤ 2, refus systématique si ≥ 3.

## Containment workspace

Suivre **§0-ter**. La description **ne peut référencer que du code dans `{project-root}`** ; tout le pipeline reste dans `{project-root}`.

## Anti-patterns

Cf. **§AP** universels. Spécifiques dev :

- **Démarrage sur un prompt trop vague** → refus initial. Demande précision (3 éléments concrets minimum).
- **Skip analyste sur une feature complexity ≥ 2** → violation. analyste obligatoire sauf niv 1 trivial explicite.
- **Skip de la section « critères d'acceptation testables »** du pm → violation non-négociable pm.
- **Production de code avant validation archi par l'architecte** (niv ≥ 3) → violation pipeline.
- **Skip de l'advanced-elicitation niv 5** → violation. Obligatoire.
- **Skip de la PRD compliance niv ≥ 3** → violation recetteur.

## Relationships

- **Complémentaire** à `/egoas-agent-sitia` (orchestration quand l'opérateur ne sait pas cadrer).
- **Peut être suivi** d'un `/egoas-review` pour audit indépendant avant merge.
- **Peut déclencher `bmad-correct-course`** en Phase B si nouveau besoin émerge.
- **Alimente** `curated/decisions.md` et `curated/idioms.md` via les propositions de archiviste et dev.
