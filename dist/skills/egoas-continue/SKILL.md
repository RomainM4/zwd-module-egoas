---
name: egoas-continue
description: 'Reprend un cas egoas en cours depuis son slug. Charge state.yaml, identifie l''agent qui doit reprendre, charge les livrables requis, puis délègue. Pas de relecture transcript. Permet aux opérateurs à contexte limité de splitter un cas long sur plusieurs sessions sans perte. Robustesse en cas de crash. Porte directe du module egoas. Use when operator runs /egoas-continue <slug> or says "reprends ce cas".'
---

# /egoas-continue — Reprise de cas via state.yaml

**Porte directe** du module egoas. Reprend un cas en cours depuis son **slug** sans relire le transcript de la session précédente. Lit `state.yaml`, identifie l'agent qui doit reprendre, charge **uniquement** les livrables nécessaires à la phase courante, puis délègue.

**Deux cas d'usage principaux** :
1. **Split volontaire** — opérateur à contexte limité qui a fermé sa session précédente à une transition de phase.
2. **Reprise accidentelle** — session précédente crashée, machine redémarrée, délai opérationnel. La règle d'or §0-bis garantit que tout ce qui comptait est dans les livrables écrits.

**Pas de master** en orchestration active. `egoas-continue` est **autonome** : lit `state.yaml` et route direct vers l'agent identifié.

## On Activation

Suivre le **contrat d'activation `egoas-context.md §A` étapes 1-1bis**. Étapes spécifiques continue :

1. **Parser l'argument `<slug>`** :
   - Format attendu : `YYYY-MM-DD_<descriptor>`
   - Format long autorisé : chemin complet (`{egoas_output_folder}/<slug>/`) — extrait le slug.
   - Si argument absent → lister les 10 cas les plus récents triés par date de dernière modif, demander lequel reprendre.

2. **Localiser le dossier du cas** : `{egoas_output_folder}/{slug}/` (cas actif) ou `{project-root}/_egoas/archives/{YYYY-MM}_conversion/{slug}/` (cas archivé — autorisé mais rare).
   - Si le cas n'existe pas → message d'erreur clair + suggestion de slugs proches (similarité) + pointeur vers `archives/index.md`.

3. **Lire `state.yaml` (résolution dual-structure cf. `egoas-context.md §1-bis`)** :
   - Try `{slug}/00-pipeline/state.yaml` first (canonique pour cas niv ≥ 3).
   - Fallback `{slug}/state.yaml` (cas niv 1-2 flat ou legacy pré-§1-bis).
   - Si les **deux** présents (transition incomplete) → utiliser `00-pipeline/` canonique + warn opérateur (« cleanup manuel recommandé : un seul state.yaml par slug »).
   - Si **aucun** → refus (`« Cas corrompu : state.yaml manquant. »`) **sauf** déclenchement auto de la **capability "state.yaml recovery"**.
   - Si **présent mais incohérent** → **déclencher la capability "state.yaml recovery"**.
   - Si présent et cohérent → continue vers Étape 1.

### Étape 0-bis — Capability "state.yaml recovery"

Couvre le cas d'un crash de session où un agent a produit du travail sans avoir pu MàJ `state.yaml`. Au lieu d'un refus sec, **reconstruire un state.yaml candidat** à partir de l'inspection du dossier et le **proposer à l'opérateur pour validation**.

**Méthode** :

1. **Inspection du dossier `{egoas_output_folder}/{slug}/`** (selon `egoas-context.md §1-bis` : niv 1-2 flat, niv ≥ 3 sous-dossiers numérotés) :
   - Livrables Phase A présents (`case-brief.md` ou `01-discovery/case-brief.md` → analyste-done ; `product-brief.md` ou `02-planning/product-brief.md` → pm-done ; `architecture.md` ou `02-planning/architecture.md` → architect-done)
   - `sprint-status.yaml` ou `00-pipeline/sprint-status.yaml` présent → extraire `stories_progress`
   - `workfiles/` non-vide + logs build verts → dev a tourné, probablement `dev-story` ou `dev-done`
   - `reviews/review-*.md` ou `03-execution/reviews/review-*.md` présents → recetteur a tourné, extraire le verdict
   - `final.md` présent → archiviste a tourné, cas probablement `done`
2. **Reconstruction** d'un `state.yaml` candidat en combinant les indices.
3. **Présentation à l'opérateur** (mode interactif) : YAML proposé + indices utilisés + 3 options (Accepter / Éditer / Abandonner).
4. **Mode headless** : **jamais de recovery auto en headless**. Refus + pointer vers mode interactif.
5. **Trace** : événement consigné dans `daily/` avec tag `[egoas-continue][state-recovery]`.

Une fois le state.yaml validé, poursuivre avec Étape 1 normalement.

## Pipeline

### Étape 1 — Identification du point de reprise

Depuis `state.yaml`, extraire :

- `current_phase` (`A` / `B` / `C` / `done`)
- `current_step`
- `stories_progress` (niv ≥ 4)
- `last_agent`
- `resume_hints.next_agent`
- `resume_hints.required_inputs`

Si `current_phase: done` → cas terminé. Refus sauf `--force`.

### Étape 2 — Budget check

Estimer le coût tokens de la phase à reprendre :
- Taille des livrables requis
- Estimation du code à lire
- Taille `egoas-context.md` + curés pertinents (typiquement 15-30k)

Comparer au budget disponible (`egoas_context_budget_tokens`) :
- **< 50 %** : reprise sereine.
- **50-80 %** : warning léger.
- **> 80 %** : proposer un **autre angle de split** :
  - Si niv 4-5 en `stories_progress` → reprendre une **seule story** au lieu de la phase entière
  - Si Phase C multi-stories → reprendre une story review à la fois
  - Si impossible (cas monolithique niv 1-3) → warning + recommandation de basculer sur un modèle plus grand

### Étape 3 — Chargement des livrables requis

Selon `resume_hints.required_inputs` :

1. Lire **chaque livrable listé** dans l'ordre.
2. Lire `{project-root}/_egoas/egoas-context.md` (règles transverses).
3. Lire `{egoas_memory_folder}/index.md` (index sémantique). **Pas de lecture `curated/*.md` en bloc à la reprise.** L'agent invoqué fera son propre lookup ciblé.
4. **Ne pas** lire les `daily/*.md` de la session précédente (règle d'or : tout vit dans les livrables).
5. **Ne pas** re-scanner les sources VCS intégralement. Charger uniquement les fichiers explicitement référencés.

### Étape 3-bis — Mode multi-stories (flag `--stories <n>`)

Pour les cas niv 4-5 avec **stories** en cours, par défaut `egoas-continue` reprend **une étape**. Mais si le budget le permet, l'opérateur peut vouloir traiter **N stories d'affilée** dans la même session.

**Flag `--stories <n>`** : enchaîne jusqu'à N stories dans la session courante, avec budget check entre chaque.

**Comportement** :

1. Identifier toutes les stories `draft` ou `review` restantes dans `stories_progress`.
2. Estimer le coût cumulé des N prochaines stories.
3. Si budget cumulé > 80 % : avertir l'opérateur, proposer N' < N réaliste, ou continuer avec warning.
4. Boucle : invoquer agent → re-vérif budget → story suivante → arrêt si budget dépasse.
5. MàJ `state.yaml` à chaque story.

**Garde-fou** : ce mode est **réservé au contexte 1M** (Opus). En contexte 256k/200k, le flag est accepté mais le budget check coupera quasi toujours à 1 story max.

### Étape 4 — Invocation de l'agent de reprise

Selon `resume_hints.next_agent` :

| Valeur | Agent invoqué | Typique après |
|---|---|---|
| `egoas-agent-analyste` | analyste | Intake initial |
| `egoas-agent-pm` | pm | Après analyste |
| `egoas-agent-architecte` | architecte | Après pm niv ≥ 3 |
| `egoas-agent-dev` | dev | Après Phase A ou entre stories niv ≥ 4 |
| `egoas-agent-recetteur` | recetteur | Après Phase B ou reprise review après NO-GO |
| `egoas-agent-archiviste` | archiviste | Après Phase C GO |
| `egoas-agent-sitia` | master | Reprise d'orchestration (rare) |
| `null` | — | `current_phase: done`, refus sauf `--force` |

L'agent invoqué reçoit :
- Chemin du dossier du cas
- Chemin des livrables chargés (déjà en contexte)
- Instruction : *« Reprise via /egoas-continue. Le state.yaml indique current_step={step}. Poursuis à partir de là selon ton brief. »*

### Étape 5 — Après l'agent

L'agent reprend son travail normalement. À sa fin d'étape, il **MàJ `state.yaml`** comme en session standard (règle d'or §0-bis).

Le workflow `egoas-continue` s'arrête après l'invocation — il ne chaîne pas automatiquement les phases suivantes. Si plusieurs phases restent, l'opérateur relance `/egoas-continue {slug}` autant de fois que nécessaire.

### Étape 6 — daily

Pas de slug propre pour `egoas-continue` (il n'est pas un cas). Append simple dans `{egoas_memory_folder}/daily/YYYY-MM-DD.md` avec tag `[egoas-continue]` :

1. Slug repris
2. Phase + step détectés au chargement
3. Agent invoqué
4. Budget estimé / budget dispo
5. Suggestions de split appliquées (si niveau 4-5 avec stories)

## Restitution opérateur (reprise de cas)

À l'invocation, après chargement, **annoncer à l'opérateur** suivant **`egoas-context.md §R`** : tableau récapitulatif (slug, current_phase, current_step, last_agent, stories_progress si niv ≥ 4, prochain agent, livrables chargés, budget tokens estimé), action icône (typiquement 🟢 GO reprise ou 🟡 VALIDATION si recovery), liens markdown vers `state.yaml` + livrables clés.

## Mode headless

Suivre **§Modes**. `/egoas-continue <slug> --headless` — budget check warning uniquement (jamais bloquant) ; l'agent invoqué respecte ses règles headless ; pas de validation opérateur sur les soft gates. **Capability "state.yaml recovery" interdite en headless** — risque trop élevé.

## Mode `--force`

`/egoas-continue <slug> --force` permet de reprendre :
- Un cas `current_phase: done` (pour compléter/réviser)
- Un cas avec `state.yaml` partiellement incohérent (pour rescue manuel)

L'opérateur prend la responsabilité des effets. Recommandation : précéder de `/egoas-review {slug}` pour diagnostiquer.

## Containment workspace

Suivre **§0-ter**. Toute la lecture dans `{project-root}/_egoas/` + livrables workspace ; pas d'intégration externe (même pour un cas initié par `/egoas-fix-bug`, la lecture du ticket est considérée acquise via `case-brief.md` déjà produit).

## Anti-patterns

Cf. **§AP** universels. Spécifiques continue :

- **Relecture du transcript de la session précédente** → violation règle d'or §0-bis.
- **Re-scan intégral des sources VCS** → violation. Uniquement les fichiers référencés.
- **Scan `archives/` intégral** pour trouver le slug → violation **§12**. Passer par `archives/index.md`.
- **Reprise d'un cas avec `state.yaml` incohérent** sans diagnostic ni `--force` → violation sécurité.
- **Reprise d'un cas `done` sans `--force`** → violation.
- **Chargement de tous les `curated/*.md` systématiquement** → gaspillage tokens. Charger `memory/index.md` seul.
- **Lecture `state.yaml` uniquement à la racine du slug** (sans fallback dual-structure §1-bis) → cas niv ≥ 3 manqué. Toujours essayer `{slug}/00-pipeline/state.yaml` en premier puis fallback `{slug}/state.yaml`.

## Relationships

- **Complémentaire** à toutes les autres portes. Peut reprendre un cas initié par n'importe quel workflow egoas-* dès qu'un `state.yaml` cohérent existe.
- **Activé par** :
  - Recommandation explicite du master (capability Context budget monitoring)
  - Reprise accidentelle (crash, redémarrage)
  - Reprise volontaire plus tard
- **Ne déclenche pas** de flux spécifique côté `/egoas-memory-cure` — un cas en cours de reprise reste actif dans `egoas-court/`.
