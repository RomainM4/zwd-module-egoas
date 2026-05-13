---
name: egoas-migrate-v12
description: 'Migre un lot de fenêtres EGO V11 → V12 depuis un ticket Redmine. Reprend la logique existante (lots, ordre feuilles-d''abord, recette 22 points) pluggée dans le pipeline EGOAS v2. Marie (inventaire lot) → Jean (1 epic = 1 lot, 1 story = 1 fenêtre) → Victor (plan migration strict selon _egoas/docs/reference/migration_des_fenetres_v11_v12.md) → Amélie (migration par fenêtre) → Clara (recette 22 points par fenêtre) → Pauline (final.md + sync idioms inter-fenêtres). Porte directe du module EGOAS. Use when operator runs /egoas-migrate-v12 <url> or says "migre ce lot de fenêtres V11 vers V12".'
---

# /egoas-migrate-v12 — Migration lot fenêtres V11 → V12

**Porte directe productive** du module EGOAS, **bypass Sitia**. Migre un lot de fenêtres EGO de V11.7 vers V12.0 depuis un **ticket Redmine de lot**. Reprend la **logique de migration existante** (pas de réinvention) et la plugge dans le pipeline EGOAS v2.

**Logique conservée** (éprouvée par l'équipe EGO en production) :
- Lot de fenêtres piloté par un ticket Redmine dédié
- **Ordre feuilles-d'abord** : sous-fenêtres les plus profondes avant les parents
- **Recette 22 points** par fenêtre (cf. `_egoas/docs/recettes/feuille_recette_dev_fenetre_ego.md`)
- Pas de validation intermédiaire au sein d'un lot — revue à la fin de chaque fenêtre
- Strict suivi de `_egoas/docs/reference/migration_des_fenetres_v11_v12.md` + `_egoas/docs/reference/pratiques_de_devs_v12.md`

**Complexité typique** : **4** (lot normal de 5-15 fenêtres). **5** si lot massif ou fenêtres critiques.

**Agents invoqués** (pipeline complet A-B-C) :
- Marie → inventaire + ordre feuilles-d'abord + `case-brief.md`
- Jean → 1 epic = 1 lot, 1 story = 1 fenêtre, `sprint-status.yaml`
- Victor → `architecture.md` avec **frontière V11/V12 explicite** + patterns V12 à appliquer
- Amélie → migration **fenêtre par fenêtre**, recette 22 points exécutée
- Clara → **pré-revue du plan** + **post-revue par fenêtre** (3 couches + 5 axes + recette 22 points validée)
- Pauline → `final.md` du lot + **sync inter-fenêtres `curated/idioms.md`** (cf. capability dédiée)

## On Activation

Suivre le **contrat d'activation `egoas-context.md §A` étapes 1-1bis**. Étapes spécifiques migrate-v12 :

1. **Lire `{project-root}/_egoas/integrations.yaml`** — récupérer `redmine.base_url`, `redmine.access_mode`. Refus si `redmine.enabled: false`. Cf. brief `egoas-fix-bug` pour le pattern complet.

2. **Lire les docs transverses** obligatoires dans `_egoas/docs/` :
   - `_egoas/docs/reference/migration_des_fenetres_v11_v12.md` — **guide maître**, suivi strict
   - `_egoas/docs/reference/pratiques_de_devs_v12.md` — patterns V12 (ClassManager, `_SPE`, etc.)
   - `_egoas/docs/recettes/feuille_recette_dev_fenetre_ego.md` — recette 22 points

3. **Parser l'argument** :
   - URL Redmine complète ou `#numéro` seul
   - Si absent → demande interactive

4. **Lire le ticket Redmine** selon `access_mode` (Playwright MCP par défaut) — extraire :
   - Numéro du ticket de lot
   - **Liste des fenêtres** à migrer (format typique : liste de chemins/noms de fenêtres V11)
   - Priorités éventuelles
   - Pièces jointes (spécifications, maquettes V12)

5. **Créer le slug du lot** : `{YYYY-MM-DD}_migrate-v12-lot-{ticket-num}` + dossier `{egoas_output_folder}/{slug}/` + `state.yaml` initial avec `stories_progress: []` (rempli par Jean en Phase A).

6. **Recherche historique 4 niveaux** — appliquer **§12**. Consulter `archives/index.md` pour les lots migrés précédents — **critique** pour retrouver les idiomes appliqués et ne pas contredire (cohérence globale de la migration V11→V12).

## Pipeline

### Phase A — Analyse et plan de lot

#### A.1 — Marie (Analyste) — inventaire + ordre

1. Lecture du ticket + pièces jointes.
2. **Inventaire complet des fenêtres** du lot (via lecture ticket + scan des chemins V11 mentionnés dans `{project-root}/V11-7/V11.7-Standard/` ou branche concernée).
3. **Analyse des dépendances entre fenêtres** — chaque fenêtre parent appelle-t-elle des sous-fenêtres ? Grep sur les `.dfm` et les `.pas` pour identifier les relations `TForm.Create` / `FormShow`.
4. **Ordre feuilles-d'abord** — produire la séquence de migration : sous-fenêtres les plus profondes en premier, parents en dernier. Tout écart à cette règle doit être justifié (ex: dépendance circulaire).
5. **Cotation complexité** :
   - 3 fenêtres simples → niv 4
   - 10+ fenêtres ou fenêtres critiques (facturation, connexion BDD, EgoWebSrvc) → niv 5
6. Production `case-brief.md` :
   - Ticket + résumé
   - Inventaire des fenêtres (tableau : nom V11, chemin V11, parent(s), sous-fenêtre(s))
   - Ordre de migration feuilles-d'abord proposé
   - Risques (fenêtres critiques, dépendances inter-applicatifs)
   - Historique des lots migrés (via claude-mem et `archives/index.md`)

Validation opérateur sur l'ordre proposé (critique — un mauvais ordre = re-travail).

#### A.2 — Jean (PM) — 1 epic = 1 lot, 1 story = 1 fenêtre

1. `product-brief.md` : résumé du lot + critères d'acceptation globaux (recette 22 points validée pour chaque fenêtre, build de tous les applicatifs impactés vert).
2. `PRD.md` : contient une section par fenêtre avec ses critères d'acceptation spécifiques (sensibilité métier, interactions, etc.).
3. **`bmad-create-epics-and-stories`** : **1 seul epic = le lot**. **1 story par fenêtre**. Chaque story embarque dans son spec :
   - Chemin V11 source
   - Chemin V12 cible
   - Références au guide `migration_des_fenetres_v11_v12.md` (sections pertinentes)
   - Recette 22 points à exécuter
4. **`bmad-sprint-planning`** → `sprint-status.yaml` avec toutes les stories en `draft`, ordre respectant l'ordre feuilles-d'abord.

#### A.3 — Victor (Architecte) — plan de migration strict

1. Application stricte de `_egoas/docs/reference/migration_des_fenetres_v11_v12.md` + `_egoas/docs/reference/pratiques_de_devs_v12.md`.
2. `architecture.md` contenant **obligatoirement** :
   - Frontière V11/V12 pour ce lot (quelles fenêtres restent V11, lesquelles passent V12)
   - Patterns V12 à appliquer (ClassManager, `_SPE` métier, hérédité `.dfm`, etc.)
   - Liste **cross-applicatif** si le lot touche `_UnitSource/` (attention : migration V11→V12 touche presque toujours des parties partagées)
   - Applicatifs à rebuilder pour chaque fenêtre migrée
   - Gestion des `.lng` FR (i18n catalogue `egoas-context.md` §3) — toute clé réutilisée ou créée
3. Validation opérateur sur les grands choix (niv 4-5 obligatoire).

#### A.4 — Gate `bmad-check-implementation-readiness`

Jean + Victor co-interviennent pour vérifier que PRD + architecture + stories couvrent bien chaque fenêtre du lot avant Phase B.

#### A.5 — Clara (Recetteuse) — **pré-revue du plan**

**Spécifique migrate-v12** : Clara intervient **avant** la Phase B pour une **pré-revue du plan** :
- L'ordre feuilles-d'abord est-il cohérent avec les dépendances réelles du code V11 ?
- L'architecture de Victor respecte-t-elle strictement `migration_des_fenetres_v11_v12.md` ?
- Les critères d'acceptation par story couvrent-ils la recette 22 points ?

Verdict pré-revue : GO (on démarre Phase B) / NO-GO (retour à Victor ou Marie).

### Phase B — Migration fenêtre par fenêtre

Amélie itère **story par story** (= fenêtre par fenêtre) dans l'ordre défini par `sprint-status.yaml` :

1. `bmad-create-story` → `story-fenetre-{nom}.md` avec le spec complet (référence guide + recette).
2. **Migration de la fenêtre** :
   - Lecture V11 dans `V11-7/V11.7-Standard/...` ou branche
   - Production V12 dans `{egoas_output_folder}/{slug}/workfiles/{applicatif}/{fenetre}/`
     - Structure simplifiée — le workflow produit **toujours** en V12.0-Standard par définition, pas besoin de dupliquer `V12-0/V12.0-Standard/.../UnitSource/` dans les workfiles.
     - **Mapping copy-to-source** (appliqué par Amélie sur demande opérateur) : `workfiles/{applicatif}/{fenetre}/<file>` → `{project-root}/V12-0/V12.0-Standard/{applicatif}/UnitSource/{fenetre}/<file>`
   - Application stricte des patterns V12 (ClassManager, `_SPE` si métier spécifique, `inherited` dans `.dfm` hérités)
   - Synchronisation `.lng` FR (clés `AppLoadStr` + `ComLoadStr` V12 + `ConstLoadStr` si présent) — fichiers `.lng` placés dans `workfiles/{applicatif}/Langage/FR/{applicatif}/{unit}.lng` avec même règle de mapping copy-to-source vers `{project-root}/V12-0/V12.0-Standard/Langage/FR/{applicatif}/{unit}.lng`
   - **Exécution des 22 points de recette** — chaque point consigné dans `workfiles/recette-{fenetre}.md` avec résultat (OK / KO / N/A + justification)
3. **Build vert** de l'applicatif cible (+ tous les applicatifs impactés si `_UnitSource/` touché).
4. Transition `draft` → `review` dans `sprint-status.yaml`.

**Règle critique** : **jamais** passer à la fenêtre suivante si la précédente n'est pas en `review` avec recette 22 points OK et build vert. Cf. règles Amélie.

### Phase C — Post-revue par fenêtre + final du lot

#### C.1 — Clara (Recetteuse) — post-revue par fenêtre

Pour chaque story passée à `review` :
1. `bmad-code-review` 3 couches + 5 axes EGO compliance
2. **Vérification indépendante** des 22 points de recette (Clara ne fait pas confiance aveuglément au log d'Amélie)
3. **Comparaison V11 vs V12** : invariants comportementaux préservés ? (Analogie avec `/egoas-refactor` mais sur un périmètre défini par le guide de migration)
4. Build re-vérification
5. Verdict : GO → `review` → `done` / NO-GO → retour Amélie pour correction / GO avec réserves → arbitrage opérateur

#### C.2 — Pauline (Archiviste) — **sync inter-fenêtres idioms** (capability dédiée)

**Exception documentée à la règle "seule Sitia écrit dans curated via memory-cure"** (cf. plan module — enrichissement split-session).

À la fin de **chaque fenêtre migrée** (story passée à `done` par Clara), Pauline consigne les patterns retenus directement dans `{project-root}/_egoas/memory/curated/idioms.md`, section temporaire :

```markdown
## Patterns du lot en cours - {slug-lot}

<entrées Pauline par fenêtre, format cohérent avec le corps principal de idioms.md>
```

**Pourquoi cette exception** : un lot de 10 fenêtres sur 2 jours ne verra pas la cure hebdo. Les patterns décidés en fenêtre 1 doivent être **visibles aux agents des fenêtres 2, 3, 5, 10** — sinon incohérence inter-fenêtres.

**Rules de la section temporaire** :
- **Exception à la charge paresseuse** (`egoas-context.md` §12) : pendant la durée du lot, Victor et Amélie **Read `curated/idioms.md` systématiquement à chaque fenêtre** (pas seulement via `memory/index.md`), pour voir en direct les patterns consolidés par Pauline dans la section `## Patterns du lot en cours - {slug-lot}`. Exception motivée : les patterns inter-fenêtres doivent être visibles immédiatement sans attendre la cure hebdo qui alimenterait l'index.
- Tag de provenance : `[archiviste][inter-window-sync:{slug-lot}]` pour distinguer du corps principal.
- Jamais promue automatiquement dans le corps principal — **décision opérateur à la clôture du lot**.

#### C.3 — Clôture du lot

Quand **toutes les stories** sont en `done` dans `sprint-status.yaml` :

1. Pauline produit `final.md` **du lot entier** (template EGO + tableau par fenêtre avec verdict recette 22 points).
2. `bmad-retrospective` (niv 5 uniquement — ou niv 4 sur demande opérateur) → `retrospective-epic-lot-{ticket-num}.md`.
3. **Proposition opérateur** : la section temporaire `## Patterns du lot en cours - {slug-lot}` de `curated/idioms.md` :
   - **Option A** : intégrer au corps principal (les patterns sont généralisables aux lots futurs)
   - **Option B** : purger (patterns spécifiques à ce lot, pas d'utilité long terme)
   - **Option C** : partiel (l'opérateur choisit quelles entrées promouvoir)
4. Commentaire Redmine préparé dans `redmine-comment.md` (format `#{ticket} - lot migré, {N} fenêtres, recette 22 points OK`) — posting conditionnel cf. brief `egoas-fix-bug`.

### Phase finale

MàJ `state.yaml` (`current_phase: done`) + daily entry `[egoas-migrate-v12]` + **rappel commit SVN manuel** format `#{ticket-lot} - Migration V11→V12 lot {nom}`.

## Split session (spécifique lot)

**Un lot EGOAS de migration V11→V12 ne tient presque jamais en une session**, quel que soit le budget. Règles de split :

| Budget | Stratégie |
|---|---|
| **1M (Opus)** | Session 1 : Phase A complète (inventaire + ordre + PRD + archi + pré-revue Clara). Sessions 2+ : **2-3 fenêtres par session** (création story + migration + post-revue + MàJ idioms). Flag utile : `/egoas-continue {slug} --stories 3` |
| **256k** | Session 1 : Phase A. Sessions 2+ : **1 fenêtre par session** (obligatoire). |
| **200k** | Split **intra-fenêtre** possible pour les fenêtres complexes : session = Phase B (migration), session = Phase C (recette + review + idioms sync). |

**Reprise via `/egoas-continue {slug}`** fonctionne normalement — `state.yaml.stories_progress` maintient l'avancement, `curated/idioms.md` section temporaire est accessible aux agents à chaque reprise.

## Modulation par complexité

| Niv | Contexte |
|---|---|
| **4** (défaut) | Lot de 5-15 fenêtres standard. Pipeline complet tel que décrit ci-dessus. |
| **5** | Lot massif (15+ fenêtres) OU fenêtres critiques (facturation, connexion Oracle, EgoWebSrvc, EgoRadio core) → plusieurs epics possibles (ex: 1 epic par sous-domaine métier), `bmad-advanced-elicitation` systématique sur architecture et PRD, `bmad-retrospective` obligatoire par epic. |
| **3** ou moins | Cas exceptionnel — 1-2 fenêtres isolées. Traiter plutôt avec `/egoas-refactor` + guide migration en entrée manuelle. `/egoas-migrate-v12` reste destiné aux lots Redmine structurés. |

## Restitution opérateur

À chaque fin de fenêtre migrée et fin de lot, suivre **`egoas-context.md §R`** : tableaux (recette 22 points par fenêtre, fenêtres dans l'ordre feuilles-d'abord, applicatifs rebuildés, sync inter-fenêtres `curated/idioms.md` section temporaire), identifiants explicités à la 1ère occurrence (noms de fenêtres MU**, slug-lot), action icône en fin (🟢 fenêtre done / 🟡 réserves / 🔴 NO-GO retour Amélie), liens markdown vers stories/recette/`final.md`, synthèse 3 niveaux du lot global en clôture.

**R-K5** : pas de story de tests E2E framework. La recette 22 points par fenêtre **est** la vérification de non-régression — recette manuelle documentée, pas un framework automatisé.

## Mode headless

Suivre **§Modes**. Spécifique : `/egoas-migrate-v12 <url> --headless` → **refus automatique** — un lot V11→V12 est niv 4-5 par nature, sa complexité exclut le headless. Message pointant vers mode interactif.

## Containment workspace

Suivre **§0-ter**. Spécificités migrate-v12 : lecture ticket Redmine via Playwright MCP par défaut (seule sortie HTTP) ; sources V11 lecture seule (`V11-7/V11.7-Standard/` ou branche) ; destination V12 (`V12-0/V12.0-Standard/`) via `workfiles/` + `copy_to_source.ps1` ; scripts build du workspace uniquement ; recette 22 points dans `_egoas/docs/`, exécution locale.

## Anti-patterns

Anti-patterns universels : cf. **§AP**. Spécifiques migrate-v12 :

- **Je migre une fenêtre avant ses sous-fenêtres** → violation ordre feuilles-d'abord. Retour à Marie pour re-sequencer.
- **Je skippe un point de la recette 22** → violation non-négociable. Chaque point documenté OK / KO / N/A avec justification.
- **Je mélange V11 et V12 dans le code produit** → violation frontière Victor. Rollback.
- **Pauline écrit dans le corps principal de `curated/idioms.md`** au lieu de la section temporaire du lot → violation exception documentée. Toujours dans section `## Patterns du lot en cours - {slug-lot}`.
- **Je promeus auto la section temporaire à la clôture** → violation. Décision opérateur obligatoire (Option A/B/C).
- **Je saute une fenêtre sans recette complète et build vert** → violation discipline story-par-story.
- **Je reprends un lot sans consulter la section temporaire idioms** → violation cohérence inter-fenêtres. Obligatoire à chaque reprise.
- **Je lance `/egoas-migrate-v12` en headless** → violation. Refus auto.

## Relationships

- **Complémentaire** à `/egoas-refactor` et `/egoas-dev` — `/egoas-migrate-v12` est spécialisé sur les lots de migration V11→V12 structurés par ticket Redmine.
- **Alimente massivement** `curated/idioms.md` (patterns V12 appliqués à travers le lot) et `curated/decisions.md` (choix d'archi de frontière V11/V12).
- **Peut être repris** via `/egoas-continue {slug} --stories <n>` entre fenêtres.
- **Référence** les docs transverses `_egoas/docs/reference/migration_des_fenetres_v11_v12.md`, `pratiques_de_devs_v12.md`, `feuille_recette_dev_fenetre_ego.md` — ces docs **doivent** exister et être à jour.

