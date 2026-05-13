---
name: egoas-fix-bug
description: 'Corrige un bug depuis un ticket externe (URL ou identifiant). Pipeline complet bypass egoas-agent-sitia : analyste → architecte (si archi impactée) → dev → recetteur → archiviste. Système de tickets configuré dans integrations.yaml. Porte directe du module egoas. Use when operator runs /egoas-fix-bug <url|id> or says "corrige ce bug".'
---

# /egoas-fix-bug — Correction de bug depuis ticket

**Porte directe productive** du module egoas, **bypass egoas-agent-sitia**. Pipeline complet A-B-C déclenché depuis un **ticket** d'un système de tracking externe (configuré dans `_egoas/integrations.yaml`).

**Pipeline typique** :
- `egoas-agent-analyste` → lecture ticket + diagnostic + `case-brief.md` avec root cause (ou hypothèses marquées `⚠️ HYPOTHÈSE`)
- `egoas-agent-pm` → `product-brief.md` court si complexité ≥ 2, PRD si ≥ 3
- `egoas-agent-architecte` → `architecture.md` uniquement si archi impactée (≥ 3, souvent skippé sur bugfix simple)
- `egoas-agent-dev` → fix dans `workfiles/` + build vert
- `egoas-agent-recetteur` → 3 couches review + PRD compliance + **cas ticket explicitement couvert**
- `egoas-agent-archiviste` → `final.md` + **commentaire ticket préparé**

## On Activation

Suivre le **contrat d'activation `egoas-context.md §A` étapes 1-1bis**. Étapes spécifiques fix-bug :

1. **Lire `{project-root}/_egoas/integrations.yaml`** — récupérer la section `tracker.*` (système de tracking actif). Si `tracker.enabled: false` ou non configuré → refus avec message :

   ```
   ❌ Aucun système de tickets n'est configuré dans _egoas/integrations.yaml.
      Relance /egoas-setup pour renseigner ton tracker (Redmine / Jira / GitHub Issues / autre).
   ```

2. **Parser l'argument** :
   - URL complète — validée : doit **commencer par `tracker.base_url`** lu dans `integrations.yaml`. Toute URL externe est rejetée.
   - Identifiant seul (ex: `#12345` ou `12345`) — l'URL complète est construite au runtime via `tracker.url_template`.
   - Si argument absent → demande interactive.

3. **Lire le ticket** selon `tracker.access_mode` :
   - **`playwright`** : invoquer le MCP Playwright pour naviguer sur l'URL et extraire le contenu. **L'opérateur doit être connecté dans le navigateur** — sinon page de login → l'agent remonte l'erreur proprement.
   - **`api`** : appel HTTP avec token lu dans `integrations.user.yaml`. Si token absent → refus + pointer vers `/egoas-setup`.
   - **`agentic`** : via MCP dédié configuré dans `integrations.yaml`.

   Extraire :
   - Identifiant + type de ticket
   - Titre + description
   - Branche / version cible (si l'info est présente)
   - Composant cible
   - Pièces jointes éventuelles (copier dans `{egoas_output_folder}/{slug}/workfiles/attachments/`)

4. **Créer le slug** : `{YYYY-MM-DD}_fix-bug-{ticket-id}` + dossier `{egoas_output_folder}/{slug}/` + `state.yaml` initial.

5. **Recherche historique 4 niveaux** — appliquer **§12** : l'analyste cherche systématiquement les cas similaires passés (bugs proches, même composant, même domaine) pour détecter régressions ou réappliquer un fix connu.

## Pipeline

### Phase A — Analyse

**analyste (mode diagnostic)** — plus profond qu'une first-discovery classique :

1. Lecture complète du ticket + pièces jointes
2. Identification de l'**ancrage projet** (cf. **§1**)
3. **Reproduction cognitive du bug** : quelles lignes/classes/modules sont suspectées ?
4. **Cotation de complexité 1-5** (en cas de doute tirer vers le haut)
5. Consultation `curated/bugfixes.md` ciblée selon symptôme — bug déjà croisé ? Pattern connu ?
6. claude-mem `smart_search` sur des cas proches (niv ≥ 3)
7. Production `case-brief.md` : résumé ticket + **root cause identifiée** (ou `⚠️ HYPOTHÈSE` si incertitude) + fichiers suspectés + cas similaires + risques de régression pressentis

Validation opérateur sur `case-brief.md`.

**pm** — conditionnel : skippé niv 1 ; product-brief court niv 2 (critère d'acceptation : *« scénario du ticket reproductible en régression test, bug ne se produit plus »*) ; PRD succinct niv 3 ; full PRD + epics/stories niv 4-5 si fix systémique.

**architecte** — invoqué **uniquement** si le bug touche à l'architecture (pattern manquant, frontière mal respectée, dépendance inter-composants). Skippé niv 1-2. `architecture.md` court niv 3, complet niv 4-5.

### Phase B — Fix

**dev** — `bmad-quick-dev` (niv 1-3) ou story-par-story (niv 4-5). **Spécifique fix-bug** : le dev **doit** créer un **cas de reproduction du bug** dans ses workfiles (test automatique si feasible, ou procédure manuelle documentée dans `spec-fix.md`) — sert à prouver que le fix résout bien le symptôme. Build vert obligatoire avant handoff.

### Phase C — Review + clôture

**recetteur** — 3 couches `bmad-code-review` + 6 axes compliance + **PRD compliance ciblé sur le scénario du ticket** : le cas de reproduction est-il couvert ? Régression potentielle sur d'autres flux (vs `curated/bugfixes.md`) ? Build re-vérifié vert. Verdict GO / GO avec réserves / NO-GO.

**archiviste** — `final.md` **obligatoire dès niv 2** pour tous les fix-bugs (traçabilité ticket).

#### Commentaire ticket (optionnel)

L'archiviste prépare un message au format imposé par `tracker.comment_template` (cf. `integrations.yaml`). Format générique par défaut :

```
#{ticket} - {description courte du fix}

Fix appliqué dans {fichier(s) principal(aux)} — {résumé technique 1-2 lignes}.
Scénario du ticket vérifié en reproduction : OK.
Build {composant} : ✅

Détails : voir {project-root}/_egoas/egoas-court/{slug}/final.md
```

Enregistré dans `{egoas_output_folder}/{slug}/ticket-comment.md`.

**Posting** selon `tracker.access_mode` :
- **`playwright`** : **confirmation opérateur explicite obligatoire** avant posting.
- **`api`** : POST HTTP avec token. Confirmation opérateur obligatoire en interactif.
- **`agentic`** : via MCP dédié.

**Dans tous les cas**, le draft `ticket-comment.md` reste disponible pour copie-colle manuelle (fallback).

### Phase finale — state.yaml + daily + commit VCS

1. MàJ `state.yaml` (`current_phase: done`).
2. Daily entry avec tag `[egoas-fix-bug]` : ticket + complexité + verdict + fichiers touchés.
3. **Rappel à l'opérateur** : le commit VCS est **manuel**. Format suggéré : `#{ticket} - {description}`.

## Modulation par complexité

| Niv | Pipeline |
|---|---|
| **1** | analyste (diagnostic rapide) → dev (quick-dev) → recetteur (review rapide) → archiviste (final.md court, optionnel). |
| **2** | analyste → pm (product-brief court) → dev → recetteur → archiviste (final.md court). |
| **3** | analyste → pm (PRD succinct) → architecte (si impactée) → dev → recetteur → archiviste (final.md complet). |
| **4** | Full A → B story-by-story → C par story. Fix systémique. `bmad-advanced-elicitation` proposé. |
| **5** | Idem niv 4 + plusieurs epics possibles + `bmad-retrospective` par epic. |

## Restitution opérateur

À chaque fin de phase, suivre **`egoas-context.md §R`**.

## Mode headless

Suivre **§Modes**. `/egoas-fix-bug <url> --headless` — l'analyste cote la complexité, exécute sans validation si ≤ 2, refus systématique si ≥ 3. **Jamais de posting ticket en headless** — le draft reste en fichier.

## Containment workspace + intégrations externes

Suivre **§0-ter** + **§13**. Spécificités :

- **Lecture ticket** : URL toujours construite depuis `_egoas/integrations.yaml` (jamais hardcodée).
- **Écriture ticket** : uniquement sur **confirmation opérateur explicite**. Jamais automatique.
- **Authentification** : gérée par la session navigateur (mode `playwright`) ou par `integrations.user.yaml` gitignored (mode `api`).

## Anti-patterns

Cf. **§AP** universels. Spécifiques fix-bug :

- **Skip analyste sur un bug niv 1** — autorisé **si** le ticket est explicite et mécanique. Sinon analyste obligatoire.
- **Skip de la preuve de reproduction** par le dev → violation.
- **Skip du PRD compliance recetteur** → violation.
- **Posting ticket sans confirmation opérateur** (mode interactif) → violation.
- **Posting ticket en mode headless** → interdit. Draft uniquement.

## Relationships

- **Complémentaire** à `/egoas-review` — peut servir de seconde couche d'audit avant merge.
- **Peut déclencher `bmad-correct-course`** en Phase B si scope creep détecté.
- **Alimente** `curated/bugfixes.md` via les propositions du recetteur et de l'archiviste.
