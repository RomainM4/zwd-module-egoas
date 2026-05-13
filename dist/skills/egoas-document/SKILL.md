---
name: egoas-document
description: 'Produit ou met à jour de la documentation (docs transverses ou docs de sous-système). Invoque analyste (scope), archiviste (production), recetteur (validation optionnelle). Ne produit pas de code. Porte directe du module egoas. Use when operator runs /egoas-document <topic> or says "documente ce module", "mets à jour la doc".'
---

# /egoas-document — Production / MàJ de documentation

**Porte directe** du module egoas, **non productive côté code**. Produit ou met à jour de la documentation dans `{project-root}/_egoas/docs/` — docs transverses ou docs nouvelles (sous-système, API, process).

**Différence avec `/egoas-doc-to-md`** : celui-ci convertit un doc bureautique → markdown. `/egoas-document` **produit ou met à jour** du markdown à partir d'une demande de l'opérateur. Dans la majorité des cas, l'archiviste et l'analyste lisent le code source pour produire une doc fidèle.

**Agents invoqués** :
- `egoas-agent-analyste` — scope la demande, identifie sources à lire, produit un mini-brief.
- `egoas-agent-archiviste` — produit le markdown via `bmad-write-document`, `bmad-document-project`, `bmad-update-standards`, `bmad-mermaid-generate`, ou `bmad-index-docs`.
- `egoas-agent-recetteur` (optionnel) — valide via `bmad-validate-doc` + `bmad-editorial-review-prose`/`structure` (complexité ≥ 3).

**Pas de dev**, pas de code produit, pas de build.

## On Activation

Suivre le **contrat d'activation `egoas-context.md §A` étapes 1-1bis**. Étapes spécifiques :

1. **Parser l'argument** — formats acceptés :
   - **Sujet libre** : `/egoas-document "<sujet>"` → l'archiviste choisit entre nouveau doc ou MàJ existante selon scope
   - **MàJ explicite** : `/egoas-document --update-standard <nom>` → MàJ ciblée d'une doc transverse
   - **Documentation de code** : `/egoas-document --doc-project <path-dossier>` → `bmad-document-project` sur le sous-système
   - **Indexation** : `/egoas-document --reindex` → régénère `_egoas/docs/index.md`
   - **Promotion depuis slug** : `/egoas-document --promote-from-slug <slug>` → invoque l'archiviste capability 10 (Permanent docs promotion) sur les fichiers `{slug}/workfiles/docs/**/*.md` ; cas dédié `{YYYY-MM-DD}_promote-{source-slug}` ; pas de modification du `final.md` du cas source

2. **Créer le slug** : `{YYYY-MM-DD}_doc-{short-descriptor}` + dossier `{egoas_output_folder}/{slug}/` + `state.yaml` initial.

3. **Estimer la complexité** selon scope :
   - 1 : index, MàJ mineure ou promotion `--promote-from-slug`
   - 2 : nouvelle section dans un doc existant
   - 3 : nouveau doc court (1-2 pages) ou MàJ structurelle d'une doc transverse
   - 4 : nouveau doc long (architecture, process) avec diagrammes
   - 5 : documentation d'un sous-système entier (`bmad-document-project`)

## Pipeline

### Étape 1 — Scope par analyste

Invoquer `egoas-agent-analyste` en mode **light** :
- Reformule la demande
- Identifie les **sources** à lire pour produire la doc :
  - Code source (scope limité, via Grep/Read — jamais de scan massif)
  - Docs existantes dans `_egoas/docs/` qui pourraient conflicter
  - Entrées `curated/*` pertinentes (décisions, idiomes)
  - Historique claude-mem sur le sujet
- Produit un **mini-brief** `doc-scope.md` — 10-20 lignes max : *Quoi / Pour qui / Sources à lire / Format attendu / Conflits potentiels*.

Demande validation opérateur avant l'archiviste (sauf headless).

### Étape 2 — Production par archiviste

Invoquer `egoas-agent-archiviste` selon le type de demande :

| Argument | Workflow archiviste | Livrable |
|---|---|---|
| Sujet libre / `--update-standard` | `bmad-write-document` ou `bmad-update-standards` | `{project-root}/_egoas/docs/<nom>.md` (nouveau ou MàJ) |
| `--doc-project <path>` | `bmad-document-project` | Nouveau doc + éventuelles annexes |
| `--reindex` | `bmad-index-docs` | `{project-root}/_egoas/docs/index.md` à jour |

**Règle stricte** pour les docs transverses existantes : **MàJ uniquement sur demande explicite** (flag `--update-standard` ou sujet mentionnant explicitement le nom du fichier). Jamais de MàJ silencieuse.

Mermaid parcimonieux : 0-1 niv 1-2, 0-1 niv 3, 1-2 niv 4, 2-3 niv 5.

Langue : **français** (`document_output_language`). Identifiants techniques restent en **anglais**.

### Étape 3 — Validation par recetteur (optionnel, complexité ≥ 3)

Invoquer `egoas-agent-recetteur` avec `bmad-validate-doc` + éventuellement `bmad-editorial-review-prose` / `bmad-editorial-review-structure`.

Le recetteur vérifie :
- Cohérence interne (liens non cassés, sections logiques)
- Conformité au format projet
- Qualité rédactionnelle (prose + structure)
- Pas de contradiction avec `curated/decisions.md` ou autre doc transverse

Verdict : GO / GO avec réserves / NO-GO (retour archiviste pour correction).

### Étape 4 — Placement final + index

1. Si nouveau doc → déjà placé dans `{project-root}/_egoas/docs/<nom>.md` par l'archiviste.
2. Si MàJ doc existante → écrasée en place.
3. Proposer à l'archiviste de relancer `bmad-index-docs` pour régénérer `_egoas/docs/index.md` (sauf si `--reindex` déjà demandé).

### Pipeline alternatif — `--promote-from-slug <slug>`

Mode dédié court-circuitant les étapes 1-3 standard. Invoqué directement quand l'opérateur veut promouvoir des docs depuis un slug existant (clos ou en cours) hors flow archiviste de clôture.

1. **Vérifier que le slug source existe** sous `{egoas_output_folder}/{slug}/`. Si absent → erreur claire + arrêt.
2. **Créer un cas dédié** `{YYYY-MM-DD}_promote-{source-slug}` + `state.yaml` initial (`current_phase: B`, complexité 1).
3. **Invoquer l'archiviste capability 10** (Permanent docs promotion) directement :
   - Scan `{source-slug}/workfiles/docs/**/*.md`.
   - Présentation interactive du tableau des candidats à l'opérateur (chemin source / taille / H1 / cible proposée modifiable).
   - Validation explicite case par case.
   - Exécution déplacement (cf. archiviste capability 10).
4. **Pas de modification** du `final.md` ni du `state.yaml` du cas source — la promotion est externalisée dans le cas dédié.
5. **`final.md` court** dans le cas dédié (template variante `--promote-from-slug`) listant : slug source, fichiers promus, chemins cibles, collisions résolues.
6. MàJ `state.yaml` du cas dédié (`current_phase: done`) + daily entry `[egoas-document]`.

**Refus en headless** — `/egoas-document --promote-from-slug <slug> --headless` retourne un message clair pointant le mode interactif. Aucune promotion sans validation explicite.

### Étape 5 — final.md court + state.yaml + daily

L'archiviste produit un **`final.md` court** dans `{egoas_output_folder}/{slug}/` :

```markdown
# Final — {slug}

**Date** : YYYY-MM-DD
**Type** : Documentation
**Complexité** : {1-5}

## Demande
(1-3 lignes)

## Livrable
- Doc produite/MàJ : `{project-root}/_egoas/docs/<nom>.md`
- Taille : <lignes>
- Mermaid : <n> diagrammes

## Validation recetteur (si applicable)
- Verdict : GO / GO avec réserves / NO-GO
- Liens : `reviews/validation.md`

## Liens
- `doc-scope.md`
- `_egoas/docs/<nom>.md`
```

MàJ `state.yaml` (`current_phase: done`) + daily entry avec tag `[egoas-document]`.

## Modulation par complexité

| Niv | Pipeline |
|---|---|
| **1** | archiviste seul (pas d'analyste si demande triviale ex : `--reindex`, `--promote-from-slug`). Pas de recetteur. |
| **2** | analyste light → archiviste. recetteur optionnel. |
| **3** | analyste → archiviste → recetteur (`bmad-validate-doc`). `final.md` court obligatoire. |
| **4** | analyste → archiviste (Mermaid 1-2) → recetteur (validate + editorial-review-structure). Propositions curated si patterns récurrents. |
| **5** | analyste → archiviste (`bmad-document-project` complet + Mermaid 2-3) → recetteur (validate + editorial-review prose + structure) → archiviste propose MàJ `_egoas/docs/index.md`. |

## Mode headless

Suivre **§Modes**. `/egoas-document <topic> --headless` — l'analyste skip les questions, l'archiviste produit sans validation intermédiaire, le recetteur valide en autonomie. **Jamais** de MàJ d'une doc transverse existante en headless sans `--update-standard` explicite. **Jamais** de promotion `--promote-from-slug` en headless (refus systématique, impact workspace-wide).

## Containment workspace

Suivre **§0-ter**. Sources lues uniquement dans `{project-root}` ; docs produites toujours dans `{project-root}/_egoas/docs/` ; workfiles dans `{egoas_output_folder}/{slug}/`.

## Anti-patterns

Cf. **§AP** universels. Spécifiques document :

- **Production de code** → violation. `/egoas-document` ne touche pas au code.
- **MàJ doc transverse sans `--update-standard`** → violation. Demande explicite obligatoire.
- **Surcharge de diagrammes Mermaid** → violation règle archiviste.
- **Rédaction en anglais** → violation. Markdown en français, identifiants techniques en anglais.
- **Conflits détectés par analyste dans `doc-scope.md` ignorés** → incohérence workspace. Résoudre avant production.
- **`--promote-from-slug` invoqué en mode headless** → refus systématique. Validation opérateur obligatoire (impact workspace-wide).
- **`--promote-from-slug` modifiant le `final.md` ou le `state.yaml` du cas source** → violation. La promotion vit dans un cas dédié `{date}_promote-*`, le cas source reste inchangé.

## Relationships

- **Complémentaire** à `/egoas-doc-to-md` (conversion).
- **Peut être lancé après** un gros cas `/egoas-dev` ou `/egoas-refactor` pour consolider la doc produite.
- **Ne déclenche jamais** `/egoas-review` automatiquement.
