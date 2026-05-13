---
name: egoas-roadmap
description: 'Synchronise `_egoas/roadmap.md` (vue projet) — sections AUTO délimitées par markers HTML régénérées depuis state.yaml, le reste du fichier est éditable libre. 5 sections AUTO (gantt-cas, cas-actifs, stories-detail, cas-archives, backlog-egoas) + 5 modes (interactive/headless/check-only/dry-run/bootstrap). Porte directe du module egoas. Use when operator runs /egoas-roadmap or says "génère la roadmap", "synchronise la roadmap", "où en est le projet".'
---

# /egoas-roadmap — Synchronizer roadmap projet

**Porte directe utilitaire** du module egoas. Synchronise `_egoas/roadmap.md` (vue projet workspace-level) en mode **synchronizer markers** : les sections AUTO délimitées par `<!-- BEGIN AUTO: <id> -->` / `<!-- END AUTO -->` sont régénérées depuis les `state.yaml` des cas actifs/archivés, le reste du fichier (vision long terme, runtime hardware, sub-Gantts macro, backlogs projet-wide) est **préservé octet-à-octet** à chaque run.

**Différence avec `_journal.md`** : `_journal.md` est une trace chronologique append-only ligne-par-clôture (vit dans `{egoas_output_folder}/_journal.md`). `roadmap.md` est une **vue agrégée + éditable** au niveau workspace.

**Pas de master**, pas d'agent invoqué. Skill autonome qui exécute un helper Python.

**Complexité typique** : 1 (Trivial). Pas d'analyste, pas de pm, pas de recetteur.

## On Activation

Suivre le **contrat d'activation `egoas-context.md §A` étapes 1-1bis**. Étapes 2-4 non applicables (workflow utilitaire sans cas amont).

1. **Vérifier la présence de Python + PyYAML** : `python --version` + `python -c "import yaml"`. Si Python absent ou PyYAML manquant → message clair pointant vers `pip install pyyaml` et **arrêt**.

2. **Parser les flags** :
   - Aucun flag → mode **interactif** (défaut, preview)
   - `--headless` / `-H` → mode headless (synchronise zones AUTO sans prompt)
   - `--check-only` → exit 1 si drift sur zone AUTO ou si fichier absent / sans markers, exit 0 sinon
   - `--dry-run` → affiche stdout, ne touche pas au fichier
   - `--bootstrap` → génère skeleton initial si fichier absent ; refuse si existant sans markers

## Pipeline

### Étape 1 — Invocation du helper

Bash invocation depuis le skill root :

```
python "{skill-root}/scripts/roadmap-generator.py" --workspace "{project-root}" --mode <mode>
```

Le helper :

1. **Glob** `{project-root}/_egoas/egoas-court/*/00-pipeline/state.yaml` ∪ `{project-root}/_egoas/egoas-court/*/state.yaml` (legacy/flat). Pour chaque slug unique, prend `00-pipeline/` si présent, sinon fallback (cf. `egoas-context.md §1-bis` résolution dual-structure).
2. Idem `{project-root}/_egoas/archives/*/<slug>/...` (cas archivés).
3. **Parse** chaque `state.yaml` : extraction canonique egoas §T (`current_phase`, `current_step`, `complexity`, `created`, `last_updated`, `stories_progress`, `resume_hints`, `last_agent`) + `roadmap_extras.{blocker, archive_note, backlog}` si présents.
4. **Construit** le dict des 5 sections AUTO (cf. § Sections AUTO ci-dessous).
5. **Synchronise** ou compare selon mode (cf. § Modes).

### Étape 2 — Validation opérateur (mode interactif uniquement)

Si mode interactif :
- Helper Python affiche **preview** du résultat de splice (sans écrire).
- Skill prompt opérateur : `Synchroniser les zones AUTO ? (Y/n)`
- Si **Y** → relancer helper en mode `--headless` pour appliquer.
- Si **N** → abort sans modification.

Modes `--headless`, `--check-only`, `--dry-run`, `--bootstrap` skippent ce prompt.

### Étape 3 — daily entry

Append dans `{egoas_memory_folder}/daily/YYYY-MM-DD.md` avec tag `[egoas-roadmap]` :

1. Mode utilisé
2. Nombre de cas actifs scannés / archivés scannés
3. Drift détecté (oui/non, mode `--check-only`)
4. Champs `roadmap_extras` dépréciés rencontrés (warning éventuel)

## Sections AUTO (5)

Délimitées par markers HTML `<!-- BEGIN AUTO: <id> -->` ... `<!-- END AUTO -->`. Régénérées à chaque run, le reste du fichier reste intact.

| ID | Contenu | Source |
|---|---|---|
| `gantt-cas` | Mermaid Gantt simple cas egoas actifs/archivés | `created` + `last_updated` + `current_phase` |
| `cas-actifs` | Table `\| Slug \| Phase \| Niv \| Last updated \| Stories \| Last agent \| Bloqueur \|` | canonique `state.yaml` + `roadmap_extras.blocker` |
| `stories-detail` | Sous-section par cas avec table `\| Story \| Status \|` (toutes les keys de `stories_progress`) | `stories_progress` dict |
| `cas-archives` | Table archives avec `archive_note` | `_egoas/archives/*` + `roadmap_extras.archive_note` |
| `backlog-egoas` | Backlog extrait `resume_hints` + `roadmap_extras.backlog` | aggregation cas actifs |

**Hors markers** : tout le reste du fichier (vision long terme, runtime hardware, sub-Gantts long-terme, backlogs projet-wide, sprint commentary, notes…) est **éditable libre** par l'opérateur.

## Container opt-in `roadmap_extras` (workspace)

Pour enrichir les tables AUTO sans coupler le module au schéma du workspace, l'opérateur ajoute dans le `state.yaml` du cas (top-level) :

```yaml
roadmap_extras:
  blocker: "<courte description du bloqueur courant>"          # affiché dans table cas-actifs
  archive_note: "<note de clôture concise>"                    # affiché dans table cas-archives
  backlog:                                                     # surcharge l'extraction resume_hints
    - { id: 1, item: "Story X", effort: "30 min", blocks: "Y" }
    - { id: 2, item: "...", effort: "...", blocks: "..." }
```

Aucun champ `roadmap_extras.*` n'est obligatoire.

## Modes

Suivre **§Modes**. Cinq modes exposés.

| Mode | Comportement | Cas d'usage |
|---|---|---|
| **`interactive`** (défaut) | Preview du splice + prompt Y/N. Aucune écriture si N. | Run quotidien opérateur |
| **`--headless`** | Synchronise les zones AUTO du fichier existant sans prompt. Refuse si fichier absent ou sans markers. | Scripts opérateur, post-édition state.yaml |
| **`--check-only`** | exit 1 si drift sur zones AUTO, fichier absent, ou sans markers. Sinon exit 0. Ne touche pas au fichier. | CI / pre-commit hook |
| **`--dry-run`** | Affiche le résultat sur stdout. Ne touche pas au fichier. | Preview sans risque |
| **`--bootstrap`** | Si fichier absent → génère skeleton avec 5 markers AUTO + sections manuelles vides. Si présent **avec** markers → comportement `--headless`. Si présent **sans** markers → refus dur (backup recommandé puis rename, ensuite relance). | Initialisation workspace |

**Refus dur** du mode `bootstrap` sur fichier existant sans markers : sécurité opérateur, jamais d'écrasement automatique.

## Champs `roadmap_extras` non supportés

Seuls trois champs `roadmap_extras` sont reconnus (cf. § Container opt-in) : `blocker`, `archive_note`, `backlog`. Tout autre champ (par exemple `vision`, `runtime_state`, `custom_*`) est ignoré ; le helper émet un warning stderr si détecté dans `state.yaml`. Le contenu de ce type d'information vit **en clair dans le markdown manuel** (entre les zones AUTO), où il reste éditable libre et survit à la clôture du cas qui le portait.

Recommandation : placer ce contenu directement dans `_egoas/roadmap.md` (sections manuelles) plutôt que dans `state.yaml`.

## Idempotence

**Zones AUTO byte-identical re-run** sur un workspace au même état :
- Encoding UTF-8 LF strict (pas de BOM, pas de CRLF)
- Pas de timestamp dynamique dans le contenu (sauf `<!-- last regenerated: <date> -->` dans le skeleton bootstrap, désactivable via `--no-timestamp`)
- Ordre des cas stable (tri par `created` asc, slug asc en cas d'égalité)
- Comparaison `--check-only` avec normalisation `rstrip + LF`

**Zones manuelles** : préservées octet-à-octet à chaque synchronisation.

## Containment workspace

Suivre **§0-ter**. Helper Python lit uniquement `{project-root}/_egoas/egoas-court/*` + `{project-root}/_egoas/archives/*`. Écrit uniquement `{project-root}/_egoas/roadmap.md`. Aucun appel externe (pas d'API GitHub, pas de service tiers).

## Anti-patterns

Cf. **§AP** universels. Spécifiques roadmap :

- **Édition à l'intérieur d'une zone AUTO** → écrasée à la prochaine run. L'info source des sections AUTO doit vivre dans le `state.yaml` du cas (champs canoniques §T ou `roadmap_extras` réduit).
- **Sortie hors `{project-root}/_egoas/roadmap.md`** → violation containment §0-ter.
- **Canonification de champs custom workspace** dans le helper → violation séparation module/projet. Tout custom **éditorial** (vision, runtime, etc.) vit en clair dans le markdown manuel ; tout custom **structurel** pour les tables AUTO passe par les 3 champs `roadmap_extras` documentés.
- **Auto-trigger sur pre-commit hook sans validation opérateur** → mode `--check-only` recommandé en CI ; mode `--headless` réservé aux scripts opérateur explicites.
- **Lecture `state.yaml` uniquement à la racine du slug** → cas niv ≥ 3 manqué. Toujours dual-structure §1-bis.
- **Mode `--bootstrap` sur fichier existant sans markers avec écrasement** → interdit. Le helper refuse + suggère backup manuel.

## Relationships

- **Complémentaire** à `_journal.md` (chronologique append-only) et `archives/index.md` (catalogue archives).
- **Lu par** : opérateur (preview Markdown VS Code Ctrl+Shift+V) + autres skills egoas qui veulent une vue agrégée.
- **Ne déclenche pas** d'autre workflow.

## Dépendances externes

- **Python ≥ 3.11** : bloquant. Vérifié à l'étape 1 d'On Activation.
- **PyYAML** : bloquant. Vérifié à l'étape 1.

## Restitution opérateur

Suivre **`egoas-context.md §R`** : tableau récapitulatif (mode, cas actifs scannés, archivés scannés, drift détecté si `--check-only`, champs dépréciés rencontrés), action icône (🟢 GO si écriture OK / 🟡 VALIDATION en interactif / ⚪ INFO en dry-run / 🔴 BLOQUÉ si drift en check-only ou refus bootstrap), liens markdown vers `_egoas/roadmap.md`.
