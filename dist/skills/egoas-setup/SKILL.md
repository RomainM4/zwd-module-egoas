---
name: egoas-setup
description: 'Installe ou reconfigure le module egoas dans ce projet. Use when the user runs /egoas-setup or says "install egoas module", "configurer egoas", "setup egoas".'
---

# egoas Module Setup

Installe et configure le module **egoas** (orchestrateur `egoas-agent-sitia` + agents wrappés sur BMad + workflows portes directes) dans l'instance BMad partagée `{project-root}/_bmad/`.

## On Activation

1. Lire `./assets/module.yaml` pour les variables du module (code = `egoas`).
2. Vérifier si `{project-root}/_bmad/custom/config.toml` contient déjà une table `[egoas]` — si oui, informer l'opérateur que c'est une **mise à jour** (les valeurs existantes seront utilisées comme défauts).
3. Vérifier que l'instance BMad de base est déjà configurée (`_bmad/config.toml` existe et contient `[core]` avec `output_folder`, `document_output_language`). Si ce n'est pas le cas, signaler à l'opérateur qu'il doit d'abord lancer `/bmad-bmb-setup`.
4. Si l'opérateur passe `--headless` / `-H`, ou fournit des valeurs inline (ex: `niveau=beginner`), mapper les valeurs et sauter le prompting interactif. Afficher quand même le résumé final.

## Preflight — Validation workspace

Validation légère avant toute écriture de config :

1. **Workspace root** = `{project-root}` résolu au dossier contenant `_bmad/` et `CLAUDE.md` (le dossier `_egoas/` sera créé par ce setup, pas attendu en preflight).
2. **`.claude/`** existe (Claude Code activé sur ce workspace).
3. **Pas de validation de structure projet** : le module egoas est généraliste. Le workspace peut contenir tout type de projet (un, plusieurs, mono-repo, etc.). C'est l'`integrations.yaml` qui déclarera la nature des composants.

## Preflight — Vérification des dépendances

Reporter sous forme de tableau.

### Bloquant (arrête l'install si manquant)

- **Agents BMad parents** (wrappés par egoas) — vérifier la présence de ces skills dans `{project-root}/.claude/skills/` :
  - `bmad-agent-analyst` (parent de l'analyste)
  - `bmad-agent-pm` (parent du pm)
  - `bmad-agent-architect` (parent de l'architecte)
  - `bmad-agent-dev` (parent du dev — utilisé aussi par le recetteur en mode QA)
  - `bmad-agent-tech-writer` (parent de l'archiviste)

  Si un seul manque, arrêter et pointer vers l'install BMad.

- **Python CLI ≥ 3.11** : tester dans l'ordre `py -3 --version`, `python3 --version`, `python --version` (en vérifiant que la sortie matche `Python 3\.(1[1-9]|[2-9]\d)`). Garder le **premier launcher conforme** trouvé. Utilisé par `merge-config.py` (qui nécessite `tomllib` stdlib disponible 3.11+) et par les hooks runtime egoas. **Si aucun launcher ≥ 3.11 disponible** → bloquer le déploiement (`merge-config.py` ne peut tourner sans `tomllib`).
- **Modules Python `tomlkit` + `PyYAML`** : `python -c "import tomlkit, yaml"`. Si absents → installer via `python -m pip install tomlkit PyYAML` puis re-tester. `tomlkit` est requis pour préserver les commentaires opérateur dans `_bmad/custom/config.toml`. `PyYAML` est requis pour lire `assets/module.yaml`.

### Non-bloquant (warning seulement)

- **git CLI** : `git --version` — recommandé pour les workflows VCS-aware.
- **pandoc** : `pandoc --version` — warning si absent (bloque uniquement `/egoas-doc-to-md`).
- **Outils de build du projet** : déclarés dans `integrations.yaml` plutôt que codés en dur dans le setup. Le setup signale une absence éventuelle si `integrations.yaml` les liste.

## Collect Configuration

Format tableau simple, icônes par variable, icônes sur points d'action.

```
🛠️  Config à choisir (laisse vide pour défaut)

 # | Variable                                | Défaut             | Commentaire
---+-----------------------------------------+--------------------+--------------------------------------
 1 | 🗣️  egoas_verbosity                        | beginner           | beginner / advanced
 2 | 📂 egoas_output_folder                    | _egoas/egoas-court     | dossier livrables cas actifs
 3 | 🧠 egoas_memory_folder                    | _egoas/memory        | index + daily + curated
 4 | ⚖️  complexity_auto_elicitation_threshold | 4                 | seuil déclenchement elicitation (1-5)
 5 | 🗓️  memory_cure_day                      | friday             | rappel /egoas-memory-cure
 6 | 💰 egoas_context_budget_tokens            | 800000             | 800k=Opus 1M, 200k=Sonnet 256k, 150k=Haiku 200k
 7 | 📦 egoas_archive_policy                   | by_age_days        | never / monthly / by_age_days / manual
 8 | ⏳ egoas_archive_age_days                 | 60                 | seuil âge pour archivage
 9 | 🤖 egoas_archive_action                   | suggest            | auto / suggest

🌐 Intégration tracker (optionnel) :
   Système de tickets (Redmine / Jira / GitHub Issues / autre) — laisse vide pour skip et configurer plus tard.

💬 Réponds :
   ✅ "défauts"              → tout par défaut, pas d'intégration tracker
   ✅ "défauts + <url>"      → défauts + tracker avec cette URL
   ✍️  ou liste les changements (ex : verbosity=advanced, budget=200000, tracker=https://…)
```

**Ventilation technique — 9 variables totales, dont 5 user_setting** :

| # | Variable | user_setting | Destination |
|---|---|---|---|
| 1 | `egoas_verbosity` | ✅ oui | `_bmad/custom/config.user.toml` table `[egoas]` |
| 2 | `egoas_output_folder` | non | `_bmad/custom/config.toml` table `[egoas]` |
| 3 | `egoas_memory_folder` | non | `_bmad/custom/config.toml` table `[egoas]` |
| 4 | `complexity_auto_elicitation_threshold` | non | `_bmad/custom/config.toml` table `[egoas]` |
| 5 | `memory_cure_day` | non | `_bmad/custom/config.toml` table `[egoas]` |
| 6 | `egoas_context_budget_tokens` | ✅ oui | `_bmad/custom/config.user.toml` table `[egoas]` |
| 7 | `egoas_archive_policy` | ✅ oui | `_bmad/custom/config.user.toml` table `[egoas]` |
| 8 | `egoas_archive_age_days` | ✅ oui | `_bmad/custom/config.user.toml` table `[egoas]` |
| 9 | `egoas_archive_action` | ✅ oui | `_bmad/custom/config.user.toml` table `[egoas]` |

L'écriture cible toujours `_bmad/custom/` — jamais `_bmad/config.toml` ni `_bmad/config.user.toml` (managed par BMad installer, écrasés à chaque réinstallation BMad). `merge-config.py` lit `_bmad/config.toml` (managed) **uniquement pour valider** que BMad est configuré (présence de `[core] output_folder` + `document_output_language`).

**Règles de parsing des réponses** :

- Réponse vide → tous les défauts.
- Réponse en langage naturel → extraire les paires clé=valeur, le reste reste au défaut.
- Réponse au format JSON → lire telle quelle.
- Valeur invalide → rejeter, re-demander avec message clair.
- Mode `--headless` → tous les défauts appliqués sans prompt.

**Ne pas redemander** `user_name`, `communication_language`, `document_output_language`, `output_folder` — gérés par le setup BMad de base.

## Write Config Files

Écrire un fichier JSON temporaire avec les réponses structurées `{"module": {...}}`. Puis exécuter les deux scripts en parallèle :

```bash
python3 ./scripts/merge-config.py \
  --config-path "{project-root}/_bmad/config.toml" \
  --custom-config-path "{project-root}/_bmad/custom/config.toml" \
  --user-config-path "{project-root}/_bmad/config.user.toml" \
  --custom-user-config-path "{project-root}/_bmad/custom/config.user.toml" \
  --module-yaml ./assets/module.yaml \
  --answers {temp-file}
python3 ./scripts/merge-help-csv.py --target "{project-root}/_bmad/module-help.csv" --source ./assets/module-help.csv --module-code egoas
```

Sur Windows où `python3` n'est pas disponible, utiliser `py` à la place.

Les scripts utilisent le pattern anti-zombie : les entrées existantes pour `egoas` sont supprimées avant d'écrire les nouvelles.

Si un des scripts échoue, remonter l'erreur et arrêter.

## Initialize egoas Filesystem

Créer la structure `{project-root}/_egoas/` :

```
{project-root}/_egoas/
├── egoas-context.md                Source unique lue par tous les agents egoas-* (copié depuis ./assets/egoas-context.md à l'install)
├── integrations.yaml             Config intégrations externes (non-secrets) — cf. egoas-context.md §13
├── integrations.user.yaml        Secrets intégrations (token, credentials) — gitignore obligatoire
├── egoas-court/                    {egoas_output_folder} — livrables par cas actifs
│   └── _journal.md               (créé à l'étape "Create Output Directory")
├── archives/                     Cas archivés (rotation paramétrable)
│   └── index.md                  (placeholder, maintenu par /egoas-memory-cure)
├── memory/                       {egoas_memory_folder}
│   ├── index.md                  (généré avec en-tête si absent)
│   ├── daily/                    (dossier vide)
│   └── curated/
│       ├── decisions.md          (placeholder)
│       ├── idioms.md             (placeholder)
│       ├── bugfixes.md           (placeholder)
│       └── user-preferences.md   (placeholder)
├── docs/                         Docs opérateur à destination du LLM
│   └── index.md                  (placeholder, maintenu par l'archiviste via bmad-index-docs)
├── hooks/                        Hooks runtime egoas
│   ├── lib/egoas_hook_common.py
│   ├── pre-tool-use/svn-commit-guard.py
│   ├── pre-tool-use/memory-tag-validate.py
│   ├── stop/restitution-lint.py
│   ├── session-start/memory-cure-reminder.py
│   ├── settings.template.json    (bloc canonique fusionné dans .claude/settings.json)
│   └── README.md                 (doc opérateur runtime)
└── scripts/                      Scripts utilitaires propres au module
    ├── copy_from_source.ps1      (copié depuis ./scripts/ à l'install)
    ├── copy_to_source.ps1
    └── build_project.ps1
```

### Copie des assets du module vers le workspace

Après la création de la structure, **copier** les assets bundlés vers `{project-root}/_egoas/` :

```bash
# 1. Contexte projet — source unique lue par TOUS les agents egoas-*
cp ./assets/egoas-context.md {project-root}/_egoas/egoas-context.md

# 1-bis. CLAUDE.md workspace override — désactive auto-memory natif Claude Code, redirige vers egoas
# Si {project-root}/CLAUDE.md existe déjà : merge interactif (préserver section opérateur sous délimiteur dédié)
# Sinon : copie directe
cp ./assets/CLAUDE.md {project-root}/CLAUDE.md

# 2. Scripts de copie source ↔ workfiles (génériques, encoding-aware)
cp ./scripts/copy_from_source.ps1 {project-root}/_egoas/scripts/copy_from_source.ps1
cp ./scripts/copy_to_source.ps1 {project-root}/_egoas/scripts/copy_to_source.ps1

# 3. Script de build ciblé (utilisé par dev et recetteur pour les builds vérification)
cp ./scripts/build_project.ps1 {project-root}/_egoas/scripts/build_project.ps1

# 4. Hooks runtime egoas (Python — déployés vers _egoas/hooks/ puis fusionnés dans .claude/settings.json)
mkdir -p {project-root}/_egoas/hooks/lib/
mkdir -p {project-root}/_egoas/hooks/pre-tool-use/
mkdir -p {project-root}/_egoas/hooks/stop/
mkdir -p {project-root}/_egoas/hooks/session-start/
cp -r ./assets/hooks/* {project-root}/_egoas/hooks/

# 5. Docs de référence bundlées (charge paresseuse)
mkdir -p {project-root}/_egoas/docs/
cp ./assets/docs/final-template.md              {project-root}/_egoas/docs/final-template.md
cp ./assets/docs/intake-template.md             {project-root}/_egoas/docs/intake-template.md
cp ./assets/docs/case-brief-template.md         {project-root}/_egoas/docs/case-brief-template.md
cp ./assets/docs/prd-template.md                {project-root}/_egoas/docs/prd-template.md
cp ./assets/docs/architecture-template.md       {project-root}/_egoas/docs/architecture-template.md
cp ./assets/docs/integrations-modes.md          {project-root}/_egoas/docs/integrations-modes.md
cp ./assets/docs/tracker-integration-pattern.md {project-root}/_egoas/docs/tracker-integration-pattern.md
```

**Pourquoi copier plutôt que référencer** :
- **Pas de duplication entre skills** : `egoas-context.md` existe une seule fois dans le module et une seule fois dans le workspace.
- **Cohérent avec le containment workspace** : tous les agents lisent depuis `{project-root}/_egoas/…`.
- **Cohérent avec le découplage BMad** : les assets vivent dans `_egoas/`, pas dans `_bmad/`.

**À chaque ré-exécution de `/egoas-setup`** : les fichiers sont **re-copiés** (écrasement) pour refléter les MàJ de version. L'opérateur ne doit **pas** modifier directement `{project-root}/_egoas/egoas-context.md` — les modifications se font via bump version du module + relance setup.

### Contenu initial de `_egoas/integrations.yaml`

Si `_egoas/integrations.yaml` n'existe pas, le créer avec ce template :

```yaml
# _egoas/integrations.yaml
# Configuration des intégrations externes du module egoas.
# Secrets (tokens, credentials) → integrations.user.yaml (gitignored).

version: 0.1

# Système de tickets (optionnel) — utilisé par /egoas-fix-bug
tracker:
  enabled: false               # passera à true quand base_url est renseigné
  type: ''                     # 'redmine' | 'jira' | 'github' | 'gitlab' | 'custom'
  base_url: ''                 # ex: 'https://tracker.exemple.fr'
  url_template: '/issues/{id}' # construit : {base_url}{url_template} avec {id} substitué
  # Modes d'accès supportés :
  #   'playwright' (défaut) : Playwright MCP pilote la session navigateur déjà connectée.
  #                           Aucun token côté module — l'auth est celle du navigateur.
  #   'api'                 : HTTP direct avec token API (fallback).
  #                           Token requis dans integrations.user.yaml.
  #   'agentic'             : MCP dédié + user agentic avec droits limités.
  access_mode: 'playwright'
  comment_template: ''         # template du commentaire posté en fin de cas (optionnel)

# Framework de tests (optionnel) — utilisé par /egoas-dev /egoas-refactor /egoas-fix-bug
testing:
  enabled: false               # si true, les workflows acceptent les stories E2E framework
  framework: ''                # 'playwright' | 'cypress' | 'xunit' | 'pytest' | 'jest' | 'custom'

# VCS (par défaut : git, sans config additionnelle requise)
vcs:
  driver: 'git'                # 'git' | 'svn' | 'hg' | 'none'
  commit_format: ''            # template suggéré pour les commits (ex: '#{ticket} - {description}')

# Domaines techniques actifs dans ce workspace (informatif, lu par l'analyste)
domains:
  - ''                         # ex: '.net' | 'c' | 'asm' | 'nsis' | 'js' | 'rust' | 'go' | 'python' | 'autre'
```

**Étape interactive au setup** : demander à l'opérateur s'il souhaite renseigner un système de tickets dès maintenant. Si oui → écrire dans `integrations.yaml` et passer `enabled: true`. Si skippé → laisser vide, l'opérateur pourra le faire plus tard en éditant directement le fichier.

### Contenu initial de `_egoas/integrations.user.yaml`

```yaml
# _egoas/integrations.user.yaml
# Secrets et tokens pour les intégrations externes.
# ⚠️ JAMAIS commité — ajouté à .gitignore par /egoas-setup.

tracker:
  api_token: ''                # à remplir seulement si access_mode='api'
```

### Mise à jour `.gitignore`

Ajouter (si absent) au `.gitignore` :

```
# Secrets module egoas
_egoas/integrations.user.yaml
```

Vérifier la présence via `grep -q "integrations.user.yaml" {project-root}/.gitignore`. Si absent, append avec un en-tête.

### Contenu initial de `_egoas/docs/index.md`

Placeholder simple :

```markdown
# Index — _egoas/docs/

Dernière MàJ : (jamais — sera initialisé au premier `/egoas-document --reindex` ou à l'ajout d'une doc)

_Ce dossier contient la documentation destinée au LLM (agents egoas) : docs transverses du projet, résultats de `/egoas-doc-to-md` (conversions bureautique → markdown), et résultats de `/egoas-document` (production / MàJ de doc)._

## Docs référencées

(vide)

---

_Index entretenu par l'archiviste (egoas-agent-archiviste) via `bmad-index-docs`. Relance manuelle possible via `/egoas-document --reindex`._
```

### Contenu initial de `memory/index.md`

```markdown
# Index mémoire egoas — {project-root} workspace

Dernière curation : (jamais — lancer `/egoas-memory-cure` après quelques sessions)

## Fichiers curés

- `decisions.md` — (vide)
- `idioms.md` — (vide)
- `bugfixes.md` — (vide)
- `user-preferences.md` — (vide)

## Activité récente

(Aucune session enregistrée — les agents egoas-* commenceront à écrire dans `daily/` dès la première invocation.)
```

### Contenu initial des `curated/*.md`

Chaque fichier créé avec juste un en-tête :

```markdown
# {Titre du fichier curé}

_Alimenté via `/egoas-memory-cure` (vendredi après-midi) à partir des entrées `[{agent}][propose-curated]` dans `daily/`._
```

### Contenu initial de `archives/index.md`

```markdown
# Index des archives egoas

Dernière MàJ : (jamais — sera initialisé lors de la première rotation d'archive)
Nombre total de cas archivés : 0

_Maintenu par `/egoas-memory-cure` selon la politique configurée. Consulter `egoas-context.md` §12 pour la stratégie de recherche historique._
```

## Merge Claude Code hooks

Si un launcher Python ≥ 3.11 a été détecté au preflight, fusionner les hooks runtime egoas dans `{project-root}/.claude/settings.json` via le script `merge-hooks-settings.py` :

```bash
<launcher> ./scripts/merge-hooks-settings.py \
    --target "{project-root}/.claude/settings.json" \
    --template "./assets/hooks/settings.template.json" \
    --python "<launcher>"
```

Le script :

- Substitue le placeholder `{python}` du template par `<launcher>` dans toutes les commandes hook
- Pour chaque event présent dans le template (`PreToolUse`, `Stop`, `SessionStart`) : retire les entrées `_egoas/hooks/...` pré-existantes du target, injecte les entrées du template
- **Préserve intégralement** toutes les autres clés de `settings.json`
- Affiche un warning si des entrées hooks egoas pré-existantes sont écrasées
- Idempotent

Si le preflight a échoué (aucun Python ≥ 3.11), **sauter cette étape** et signaler à l'opérateur que les hooks ne sont pas activés (le reste du module reste fonctionnel).

## Create Output Directory

Créer `{egoas_output_folder}` (= `{project-root}/_egoas/egoas-court` en structure standard) s'il n'existe pas. Y créer également `_journal.md` initialisé si absent :

```markdown
# Journal des cours egoas

Journal append-only des sessions tenues par egoas dans ce projet.
Une ligne par cas, ordre chronologique. Utilisé pour audit, historique, apprentissage.

| Date | Slug | Complexité | Type | Agent/Workflow | Résultat |
|------|------|------------|------|----------------|----------|
```

## Post-install Summary

Afficher un résumé à l'opérateur :

```
✅ Module egoas v{version} installé / mis à jour.

Workspace : ✅ valide
Dépendances bloquantes : ✅ toutes présentes
Dépendances optionnelles :
  - git : {✅|⚠️}
  - pandoc : {✅|⚠️}

Config écrite :
  - {project-root}/_bmad/custom/config.toml (table [egoas])
  - {project-root}/_bmad/custom/config.user.toml (egoas_verbosity et autres user_setting)
  - {project-root}/_bmad/module-help.csv (entrées egoas ajoutées)

Filesystem egoas initialisé :
  - {project-root}/_egoas/
    ├── egoas-context.md  (source unique lue par tous les agents egoas-*)
    ├── egoas-court/      (→ {egoas_output_folder} + _journal.md)
    ├── archives/       (rotation paramétrable, index.md placeholder)
    ├── memory/         (→ {egoas_memory_folder}, index + daily + curated)
    ├── docs/           (docs opérateur à destination du LLM)
    └── scripts/        (copy_from_source.ps1 + copy_to_source.ps1 + build_project.ps1)

Premiers pas :
  - /egoas-help          → lister toutes les portes directes
  - /egoas-agent-sitia  → orchestration complète (premier cas)
  - /egoas-fix-bug       → correction bug depuis ticket (si tracker configuré)
  - /egoas-continue      → reprise d'un cas en cours (utile si contexte limité)
  - /egoas-memory-cure   → première cure (prévoir vendredi après-midi)
```

## Notes de design

- **Idempotent** : ré-exécution sans effet si tout est déjà OK. Si config opérateur existe déjà, ne la réécrit pas sans changement explicite.
- **Pas de génération `egoas-context.md`** — le fichier est **bundlé** dans `egoas-setup/assets/egoas-context.md` (modifiable uniquement via bump version) et **copié au workspace** au moment du setup.

## Assets et scripts bundlés

Livrés avec le skill, utilisés au moment de `/egoas-setup` :

- `./assets/module.yaml` — déclaration des variables du module (9 variables)
- `./assets/module-help.csv` — entrées (une par skill `egoas-*` exposé au `/egoas-help`)
- `./assets/egoas-context.md` — contexte projet bundlé, copié au workspace
- `./assets/CLAUDE.md` — template `CLAUDE.md` racine workspace (override auto-memory natif)
- `./assets/docs/final-template.md` — template `final.md`
- `./assets/docs/intake-template.md` — template `intake-master.md`
- `./assets/docs/case-brief-template.md` — template `case-brief.md`
- `./assets/docs/prd-template.md` — template `PRD.md`
- `./assets/docs/architecture-template.md` — template `architecture.md`
- `./assets/docs/integrations-modes.md` — détail des modes d'accès playwright/api/agentic
- `./assets/docs/tracker-integration-pattern.md` — pattern lecture ticket + posting commentaire
- `./assets/hooks/` — hooks runtime egoas (lib partagé + 4 hooks productifs + `settings.template.json` + `README.md`)
- `./scripts/merge-config.py` — merge table `[egoas]` dans `_bmad/custom/config.toml` + `_bmad/custom/config.user.toml` (nécessite Python ≥ 3.11 + `tomlkit` + `PyYAML`)
- `./scripts/merge-help-csv.py` — merge `module-help.csv`
- `./scripts/merge-hooks-settings.py` — merge hooks dans `.claude/settings.json`
- `./scripts/copy_from_source.ps1` — copie source → workfiles, encoding-aware
- `./scripts/copy_to_source.ps1` — copie workfiles → source (symétrique)
- `./scripts/build_project.ps1` — build ciblé par paramètres (driver build configuré dans `integrations.yaml`)

**Installation des dépendances Python** (si absente au premier `/egoas-setup`) :

```
python -m pip install tomlkit PyYAML
```

Si `python` n'est pas dans le PATH sous Windows, remplacer par `py`.
