---
name: egoas-refactor
description: 'Refactor ciblé sur du code existant. Pipeline bypass egoas-agent-sitia : analyste → architecte → dev → recetteur → archiviste. pm optionnel. Non-négociable : aucun changement de comportement. Porte directe du module egoas. Use when operator runs /egoas-refactor <scope> or says "refactor cette zone", "nettoie ce code".'
---

# /egoas-refactor — Refactor ciblé sans changement de comportement

**Porte directe productive** du module egoas, **bypass egoas-agent-sitia**. Refactor d'une zone de code existante (fichier, module, dossier, groupe de classes) avec **garantie de non-régression comportementale**.

**Pipeline typique** :
- `egoas-agent-analyste` → cadrage + identification dépendances + `case-brief.md`
- `egoas-agent-pm` → **optionnel** : invoqué uniquement si le refactor a des objectifs mesurables (perf, latence). La majorité des refactors purs (lisibilité, pattern) le skippent.
- `egoas-agent-architecte` → `architecture.md` décrivant la forme cible (patterns retenus, placement, frontières)
- `egoas-agent-dev` → exécution du refactor en `workfiles/` + build vert
- `egoas-agent-recetteur` → verdict **no-regression strict**
- `egoas-agent-archiviste` → `final.md` + éventuelle MàJ `curated/idioms.md` si pattern émergent

## Principe non-négociable — aucun changement de comportement

**Un refactor réussi ne change rien pour l'utilisateur final.** Les invariants à préserver :

1. **Comportements existants** — même résultat sur mêmes entrées.
2. **Interfaces publiques** — signatures préservées (sauf si explicitement décidé en Phase A → alors c'est une évolution + refactor, à documenter).
3. **Effets de bord** — logs, écritures persistance, messages utilisateurs, fichiers produits : tout identique.
4. **Performance** — pas de dégradation significative (et pas d'amélioration non plus sauf si c'est l'objectif déclaré).

**recetteur vérifie explicitement** ces invariants en Phase C. Tout écart = NO-GO automatique avec retour au dev.

## On Activation

Suivre le **contrat d'activation `egoas-context.md §A` étapes 1-1bis**. Étapes spécifiques refactor :

1. **Parser l'argument `<scope>`** — formats acceptés :
   - **Fichier unique** : `--file <relative-path>`
   - **Module/unit partagé** : `--unit <relative-path>`
   - **Dossier** : `--dir <relative-path>`
   - **Thème** : `--theme "<description>"` (l'analyste scope depuis la description)

   Si absent → demande interactive. Le scope doit être **dans `{project-root}`** (cf. **§0-ter**).

2. **Recueillir l'objectif du refactor** (interactif) : lisibilité/clarté, application d'un pattern, suppression de duplication, normalisation nommage, perf/latence (si mesurable → pm invoqué), autre.
3. **Créer le slug** : `{YYYY-MM-DD}_refactor-{short-descriptor}` + dossier `{egoas_output_folder}/{slug}/` + `state.yaml` initial.
4. **Recherche historique 4 niveaux** — appliquer **§12** : l'analyste cherche refactors similaires (détection régressions + réutilisation idiomes).

## Pipeline

### Phase A — Cadrage et conception de la forme cible

**analyste (mode cadrage refactor)** :

1. Identification de l'**ancrage projet** : branche VCS, composant, domaine technique
2. Scan de la zone : fichiers concrets touchés, dépendances entrantes et sortantes
3. Sensibilité du code partagé : si touché → **flag critique**, cross-composant garanti
4. Consultation `curated/idioms.md` ciblée selon pattern visé — l'idiome existe-t-il déjà ?
5. **Cotation de complexité 1-5**. **Critère aggravant refactor** : code partagé touché → niv ≥ 4 automatique.
6. Production `case-brief.md` : objectif + zone + liste fichiers impactés + dépendances + risques régression + cas similaires

Validation opérateur sur `case-brief.md`.

**pm** — invoqué **uniquement si** : objectif inclut une exigence mesurable (perf, latence, empreinte) OU le refactor introduit une nouvelle capacité utilisateur (rare). Sinon skippé. Si invoqué (niv ≥ 3) : `product-brief.md` court + `PRD.md` succinct avec **critères d'acceptation chiffrés**.

**architecte** — toujours invoqué sauf niv 1 trivial. Doit inclure explicitement dans `architecture.md` : forme **actuelle**, forme **cible**, **invariants à préserver** (liste explicite pour recetteur), **composants à rebuilder** si code partagé touché. `bmad-advanced-elicitation` proposé niv 5.

### Phase B — Exécution

**dev** — `bmad-quick-dev` guidé par `architecture.md` (niv 1-3) ou story-par-story (niv 4-5). **Spécifiques refactor** :

- Le dev **ne change jamais la signature publique** d'une procedure/fonction sans confirmation explicite (violation silencieuse du non-négociable).
- Si doute « refactor ou changement comportemental ? » → remonter au master/opérateur via `daily/` tag `[dev][clarification-needed]`.

Build vert obligatoire ; si code partagé touché → **tous les composants impactés** doivent être verts avant handoff.

### Phase C — Verdict no-regression strict

**recetteur (mode no-regression)** — focus spécifique sur les invariants déclarés par l'architecte :

1. **Comparaison structurelle** code avant/après : chaque procedure/fonction publique existe-t-elle toujours avec même signature ? Chaque chemin d'exécution existe-t-il toujours ?
2. **3 couches `bmad-code-review`**
3. **6 axes compliance**
4. **Invariants architecte** vérifiés un par un. Si certains ne peuvent pas l'être sans test runtime, mentionner dans le verdict + recommander une recette manuelle.
5. **Build re-verification obligatoire sur tous les composants impactés**
6. **Détection scope creep** : changement de comportement non déclaré → **NO-GO automatique** + remontée dev + éventuel `bmad-correct-course` via pm.

Verdict : GO / GO avec réserves / NO-GO. Tout changement de comportement non déclaré = **NO-GO automatique**.

**archiviste** — `final.md` avec sections refactor : Objectif (pourquoi + pattern retenu) / Fichiers impactés (avant/après par fichier) / **Invariants préservés** (rappel liste architecte + marque recetteur OK par invariant) / Composants rebuildés / Leçons. Proposition `[archiviste][propose-curated]` systématique — refactors = candidats premium.

### Phase finale

MàJ `state.yaml` (`current_phase: done`) + daily entry `[egoas-refactor]`.

**Rappel commit VCS** manuel.

## Modulation par complexité

| Niv | Pipeline |
|---|---|
| **1** | Trivial (renommage local, formatage) : analyste → dev → recetteur (check simple). Pas d'architecte, pas de pm, archiviste optionnel. |
| **2** | Refactor local < 5 fichiers : analyste → architecte (court) → dev → recetteur → archiviste. Pas de pm. |
| **3** | Refactor ciblé multi-fichiers, pattern émergent : analyste → architecte (autonome) → dev → recetteur (3 couches + invariants) → archiviste. pm optionnel. |
| **4** | Refactor transverse (multi-modules, code partagé) : analyste → pm (si perf) → architecte (validation grands choix, cross-composant obligatoire) → dev story-by-story → recetteur par story → archiviste. |
| **5** | Refactor systémique : analyste → pm → architecte (multi-options + advanced-elicitation) → dev epic par epic → recetteur + retrospective → archiviste. |

## Restitution opérateur

À chaque fin de phase, suivre **`egoas-context.md §R`** : tableaux (invariants architecte, composants rebuildés, fichiers avant/après, scope creep détecté), identifiants explicités, action icône en fin, liens markdown vers `architecture.md` (invariants) + `review-changes.md` (verdict no-regression), synthèse 3 niveaux pour cas niv ≥ 3.

## Mode headless

Suivre **§Modes**. `/egoas-refactor <scope> --headless` — l'analyste cote la complexité, exécute sans validation si ≤ 2, refus systématique si ≥ 3.

## Containment workspace

Suivre **§0-ter**. Scope rejeté si chemin absolu hors workspace ; tout le pipeline reste dans le workspace.

## Anti-patterns

Cf. **§AP** universels. Spécifiques refactor :

- **Changement de comportement non déclaré** → violation non-négociable. Rollback + remonter.
- **Modification de signature publique sans confirmation** → violation. Confirmation explicite opérateur requise.
- **Skip de la comparaison structurelle avant/après** (recetteur) → violation. Obligatoire.
- **Skip de la build re-verification sur tous les composants impactés** → violation.
- **Skip de la proposition `curated/*`** → opportunité ratée d'enrichir la mémoire. Obligatoire sauf niv 1.

## Relationships

- **Complémentaire** à `/egoas-review` — après un `/egoas-refactor`, un `/egoas-review` peut servir de seconde couche d'audit.
- **Alimente massivement** `curated/idioms.md` et `curated/decisions.md` — workflow qui génère le plus de patterns réutilisables.
- **Peut déclencher `bmad-correct-course`** si un changement comportemental est détecté en Phase C et finalement accepté par l'opérateur.
