---
title: 'egoas Context — source unique de vérité pour les agents egoas'
version: '0.1.0'
status: 'stable — release v0.1.0'
last_updated: '2026-04-30'
---

# egoas Context

Ce document est **bundlé dans le module `egoas`** (localisation : `{module-root}/egoas/assets/egoas-context.md`). Il est **lu par tous les agents `egoas-*`** à l'activation et constitue la source unique de vérité pour les conventions et règles transverses du module.

**Règle d'or** : aucun agent `egoas-*` ne peut contredire ce document. Si une règle semble manquer, elle doit être ajoutée ici (bump de version module) plutôt qu'inventée en session.

---

## §INDEX — Navigation des sections

Ce document est le **socle partagé** lu à l'activation par tous les agents egoas. Les briefs pointent ses sections via `cf. §X`. Maintenu en synchronisation à chaque évolution du bundle.

**Légende** : 🔒 immuable (bump major requis) · 📜 absorbeur (contrat partagé pointé par les briefs) · 📐 structurel · ⚙️ règle d'opération · 📚 référence · 🧭 méta

| Ancre | Nom | Type | Rôle |
|---|---|---|---|
| §0 | Curiosité active | 🔒 | Le silence n'autorise rien — enquêter, demander, proposer enrichissement |
| §0-bis | Livrables vs transcript | 🔒 | Recovery garanti via livrables + `state.yaml` |
| §0-ter | Containment workspace | 🔒 | Aucune lecture/écriture hors `{project-root}` |
| §A | Activation standard egoas | 📜 | 5 étapes communes + variantes exécutants (architecte/dev/recetteur) |
| §M | Memory contract | 📜 | Daily/curated/propositions taggées/propensions par agent |
| §Modes | Modes opératoires | 📜 | Interactif (défaut) / Headless (≤ 2 OK, ≥ 3 refus systématique) |
| §AP | Anti-patterns universels | 📜 | Violations transverses pointant vers les règles d'or |
| §P | Pipeline standard A-B-C | 📜 | Table niveau 1-5 + agents impliqués + critères aggravants |
| §T | Termination contract | 📜 | `state.yaml` + daily + propose-tags + `_journal.md` |
| §R | Restitution opérateur | 📜 | Tableaux ≥ 3 items + identifiants explicités + action icône + liens markdown + synthèse 3 niveaux |
| §1 | Workspace obligatoire | 📐 | Structure `{project-root}` + vocabulaire (branche, composant) |
| §1-bis | Structure interne d'un slug | 📐 | 4 sous-dossiers numérotés (00-pipeline, 01-discovery, 02-planning, 03-execution) + INDEX.md (niv ≥ 3) |
| §2 | Barème de complexité 1-5 | 📐 | Cotation des cas (Trivial → Systémique) |
| §5 | VCS hygiene | ⚙️ | Pacte commits (driver configurable, pas de commit auto) |
| §6 | Copy-before-modify + encoding | 🔒 | Sources lues seulement — édition dans `workfiles/` ; encoding configurable via `integrations.yaml` |
| §9 | Build de vérification | ⚙️ | Canal recommandé `build_project.ps1` (driver configurable) |
| §9-bis | Edit ciblé vs Write full rewrite | ⚙️ | Règle de modification fichier existant |
| §10 | Règles transverses divers | ⚙️ | Cache Read, `_journal.md`, refus raccourcis |
| §11 | Ce qui n'est PAS dans ce document | 🧭 | Critère dur de promotion vers ce bundle (3 critères cumulés) |
| §11-bis | Invariants assumés du système mémoire | 🧭 | 7 choix de design défendus |
| §12 | Stratégie de recherche historique | ⚙️ | Hiérarchie claude-mem → `memory/index.md` → `egoas-court/` → `archives/index.md` |
| §13 | Intégrations externes | ⚙️ | `integrations.yaml`, 3 modes (playwright / api / agentic) |

### Conventions de notation dans les briefs

- **`cf. §X`** dans un brief = renvoi à la section §X de ce fichier
- **§A à §T** = sections absorbeurs (factorisations pointées par tous les briefs au lieu d'être dupliquées)
- **§N-bis / §N-ter** = règles complémentaires (§0-bis, §0-ter, §9-bis, §11-bis)

---

## 0. Principe directeur — curiosité active des agents

**Un projet est complexe.** Il est **impossible** de documenter exhaustivement toutes ses conventions, règles, idiomes et subtilités dans ce fichier. Ce document contient les **règles foundational** — celles qui sont stables, transverses, et critiques à la correction du travail. **Le reste émerge par la pratique.**

### Posture attendue des agents `egoas-*`

1. **Traiter ce document comme un socle, pas comme une loi exhaustive.** Ce qui est ici fait foi. Ce qui n'est pas ici **n'est pas forcément libre** — c'est souvent une règle non-encore-documentée du projet hôte.

2. **Être curieux.** Avant d'appliquer un pattern par défaut (BMad ou générique), vérifier si le projet a une convention propre. Consulter :
   - `_egoas/docs/*.md` (règles métier + techniques + docs opérateur à destination du LLM)
   - `_egoas/integrations.yaml` (config tracker, framework de tests, VCS driver, encoding, etc.)
   - `memory/index.md` (index sémantique des règles curées — puis lookup ciblé dans `curated/<file>.md` selon mots-clés de la tâche, cf. §12)
   - Le code existant dans un périmètre similaire (Grep + Read)
   - L'historique claude-mem (`timeline`, `smart_search`) pour retrouver si le cas a déjà été traité

3. **Demander avant d'inventer.** Si une convention semble exister mais n'est pas documentée, **poser la question à l'opérateur** plutôt que de choisir par défaut. Un prompt court du type *« Je vois que ton code utilise le pattern X dans les modules Y et Z — c'est une convention à respecter pour ce cas aussi ?»* est toujours préférable à une application aveugle d'un pattern générique.

4. **Proposer l'enrichissement.** Quand une nouvelle règle est découverte et confirmée par l'opérateur :
   - Si elle est **stable et transverse** (applicable à tout travail futur du projet) → proposer l'ajout à `egoas-context.md` via un tag `[<agent>][propose-egoas-context]` dans le `daily/`. Sera promu lors d'un `zwd-module-builder` + bump version module.
   - Si elle est **opérationnelle** (décision, idiome, bug pattern, préférence opérateur) → proposer pour `curated/*.md` via tag **avec suffixe cible explicite** : `[<agent>][propose-curated:<file>]` où `<file>` ∈ `{decisions, idioms, bugfixes, user-preferences}`. Le suffixe désigne directement le fichier `curated/<file>.md`. **Pas de tag sans suffixe** : `/egoas-memory-cure` rejette les malformés pour éviter les devinettes.

5. **Ne jamais considérer une zone de flou comme une permission implicite.** Si le document ne parle pas d'un sujet, ce n'est pas un feu vert — c'est un **signal pour enquêter**. Le silence du document n'autorise rien.

### Anti-patterns structurants de curiosité

- **Résolution d'un placeholder `{...}` par heuristique de nom** → violation. Tous les placeholders (`{egoas_output_folder}`, `{egoas_memory_folder}`, `{memory_cure_day}`, `{egoas_context_budget_tokens}`, `{complexity_auto_elicitation_threshold}`, etc.) sont définis dans `{project-root}/_bmad/config.toml` (managed BMad) + `{project-root}/_bmad/custom/config.toml` (overrides team) + `{project-root}/_bmad/config.user.toml` + `{project-root}/_bmad/custom/config.user.toml` (overrides personal). Chaque agent doit lire ces fichiers à l'activation (étape 1-bis de son On Activation) et résoudre **tous** les placeholders de son brief à partir de ces sources (custom override managed pour les sections du module). **Deviner un chemin par heuristique de mot** est une violation explicite.
- **Lecture partielle de `egoas-context.md`** (hook Read cache / priming sémantique) puis avancée avec des trous → violation. Si `Read` retourne un contenu tronqué, l'agent **doit** contourner via `Bash sed -n` ou `Bash cat` pour obtenir le contenu complet des sections critiques. **Avancer sur des règles devinées** parce que le read a été court-circuité n'est jamais acceptable.

## 0-bis. Règle d'or — tout vit dans les livrables, pas dans le transcript

**Le transcript de conversation est volatile. Un livrable écrit est persistant.**

Cette règle cadre la stratégie de **recovery en cas de perte de contexte** (fin de session, crash, reprise via `/egoas-continue`, opérateur à contexte limité qui doit splitter).

### Principe

Un agent ne peut **pas supposer** que les agents suivants (ou lui-même lors d'une reprise future) verront la conversation passée. Toute information importante pour l'aval **DOIT** vivre dans l'un de ces supports écrits :

| Support | Usage |
|---|---|
| **Livrable de phase** (`case-brief.md`, `product-brief.md`, `PRD.md`, `architecture.md`, `story-*.md`, `review-*.md`, `retrospective-*.md`, `final.md`) | Résultat principal de chaque étape |
| **`state.yaml`** du cas | État du pipeline — phase courante, step, progress par story, next agent, required inputs |
| **`daily/YYYY-MM-DD.md`** taggé `[agent]` | Trace chronologique de la session |
| **Propositions `[agent][propose-curated:*]` ou `[agent][propose-egoas-context]`** | Savoir à promouvoir via `/egoas-memory-cure` |
| **`curated/*.md`** | Savoir durable (décisions, idiomes, bugfixes, préférences) |
| **`egoas-context.md`** (module bundle) | Règles transverses stables |

### Conséquence

Avant de rendre la main, chaque agent vérifie :

- ✅ Toutes les décisions prises sont consignées dans un livrable de phase.
- ✅ Toutes les hypothèses marquées `⚠️ HYPOTHÈSE` sont dans un livrable lisible par l'aval.
- ✅ L'état du pipeline est **mis à jour** dans `state.yaml`.
- ✅ Tout savoir réutilisable est consigné dans `daily/` avec le bon tag.

### Corollaire — `/egoas-continue` est fiable

Grâce à cette règle, `/egoas-continue <slug>` peut reprendre un cas **sans relire le transcript précédent**. Il lit `state.yaml`, les livrables requis listés dans `state.yaml > resume_hints.required_inputs`, `egoas-context.md` + curés pertinents. C'est tout.

## 0-ter. Règle de containment — jamais hors `{project-root}`

**Les agents `egoas-*` n'ont le droit de lire et d'écrire que dans `{project-root}`.**

### Zones autorisées

- ✅ Sources du projet sous `{project-root}` (lecture seule par défaut, écriture via `_egoas/scripts/copy_to_source.ps1` sur demande opérateur)
- ✅ `{project-root}/_bmad/` (infra BMad — lecture seule sauf pour `egoas-setup`)
- ✅ `{project-root}/_bmad-output/` (outputs BMad génériques)
- ✅ `{project-root}/_egoas/` (filesystem propre au module — lecture + écriture)
- ✅ `{project-root}/CLAUDE.md` (lecture seule)

### Zones interdites — toujours

- ❌ `C:\Program Files\`, `C:\Program Files (x86)\` — installs systèmes, librairies tierces
- ❌ `C:\Users\*` hors `{project-root}` — profil utilisateur, `%APPDATA%`, `%LOCALAPPDATA%`
- ❌ `C:\Windows\`, `C:\ProgramData\`
- ❌ Registre Windows (`HKLM:\`, `HKCU:\` via PowerShell)
- ❌ Variables d'environnement système (sauf lecture informative explicitement demandée)
- ❌ Tout chemin absolu hors `{project-root}` dans les commandes Bash / PowerShell / git

### Exception unique

L'**install** (`/egoas-setup`) peut vérifier la présence des CLI externes (`git/pandoc/python --version`) — vérifications **informatives** (code retour seulement), **limitées** aux CLI listées dans le brief, **exécutées une seule fois**.

---

## §A — Activation standard egoas

> **Contrat partagé d'opération.** Les sections §A à §T sont **référencées** par les briefs des agents et workflows egoas au lieu d'y être dupliquées. Tout brief peut renvoyer à `egoas-context.md §X` pour la règle générique et n'écrire que ses **spécificités**.

Tout agent ou workflow `egoas-*` exécute cette séquence à l'activation :

1. **Lire `{project-root}/_egoas/egoas-context.md`** (ce fichier).
1-bis. **Résoudre les placeholders config** — non-négociable. Lire `{project-root}/_bmad/config.toml` + `{project-root}/_bmad/custom/config.toml` + `{project-root}/_bmad/config.user.toml` + `{project-root}/_bmad/custom/config.user.toml` pour récupérer **tous** les placeholders utilisés par le brief : `{egoas_output_folder}`, `{egoas_memory_folder}`, `{egoas_archive_policy}`, `{egoas_archive_age_days}`, `{egoas_archive_action}`, `{memory_cure_day}`, `{egoas_context_budget_tokens}`, `{complexity_auto_elicitation_threshold}`, `{egoas_verbosity}`. Section module egoas vit dans `custom/config.toml` (team) et `custom/config.user.toml` (personal) sous la table `[egoas]`. **Jamais de résolution par heuristique de nom**. Si la config est absente ou malformée → refus de démarrer + redirection vers `/egoas-setup`.
2. **Charge paresseuse mémoire** — lire `{egoas_memory_folder}/index.md` (index sémantique seul, ~100 lignes max). **Pas de lecture `curated/*.md` en bloc.** Lookup ciblé : extraire 2-5 mots-clés depuis la tâche reçue, filtrer l'index, Read ciblé sur `curated/<file>.md` pour les matches pertinents (cf. §12). Exception unique : `/egoas-memory-cure` lit `curated/*.md` en entier pour vérifier non-duplication.
2-bis. **(Exécutants architecte / dev / recetteur uniquement)** Lister `_egoas/scripts/` (`ls`) pour inventorier les outils bundlés du module **avant** toute chasse aux outils dans le projet.
3. **Lire les livrables amont** selon le rôle (analyste : `case-brief.md` en cours si reprise ; pm : + `case-brief.md` ; architecte : + `PRD.md` + `project-context.md` ; dev : tout Phase A + `state.yaml` ; recetteur : tout + `workfiles/` ; archiviste : tout y compris reviews).
4. **Lire `{slug}/state.yaml`** si le cas est en cours, pour connaître `current_phase`, `current_step`, `complexity`, `stories_progress`, `resume_hints`.

### Spécificités par rôle

- **master** ajoute la lecture de `cure-log.md` (date dernière curation + activité récente + jobs post-cure) pour le rappel memory-cure et le contexte orchestration.
- **`/egoas-help`** est statique : exécute uniquement étape 1 + lecture `module-help.csv` + lecture `egoas_verbosity`. Pas d'étapes 2-4.
- **`/egoas-continue`** ajoute en étape 0 : capability « state.yaml recovery » si le fichier est manquant ou incohérent.
- **`/egoas-memory-cure`** déroge à l'étape 2 : lit `curated/*.md` en entier.

### Cache Read tronqué (rappel critique §10)

Si l'étape 1 (Read sur `egoas-context.md`) retourne un contenu tronqué, **contourner via `Bash sed -n` ou `Bash cat`** avant d'avancer. **Avancer sur des règles devinées est une violation de §10.**

---

## §M — Memory contract

Tout agent egoas respecte ce contrat mémoire :

| Lecture | Écriture |
|---|---|
| `index.md` à l'activation, lookup ciblé selon mots-clés | `daily/YYYY-MM-DD.md` append-only avec tag `[agent]` ou `[skill]` |
| `curated/<file>.md` ciblé via index | `curated/*.md` **interdit hors `/egoas-memory-cure`** (master seul autorisé) |
| `cure-log.md` (master uniquement) | `cure-log.md` **interdit hors `/egoas-memory-cure`** |

### Instrumentation retrieval

`/egoas-memory-cure` mesure à chaque cure (étape 1-bis) les **retrieval-misses** : cas où un agent émet `[propose-curated:*]` pour une règle déjà couverte par une anchor `memory/index.md`. Cette instrumentation alimente la mesure longitudinale de la qualité de l'index sémantique sans modifier le comportement runtime des agents.

### Auto-memory natif Claude Code — désactivé

Le système auto-memory natif de Claude Code (sauvegarde des feedbacks opérateur dans `~/.claude/projects/<workspace>/memory/MEMORY.md` + `feedback_*.md`) est **désactivé** dans ce workspace via `{project-root}/CLAUDE.md` (template shippé par `egoas-setup`). Toute connaissance opérateur transite par le système egoas via les tags `[<agent>][propose-curated:*]` ou `[<agent>][propose-egoas-context]` dans `_egoas/memory/daily/YYYY-MM-DD.md`. Détail : `{project-root}/CLAUDE.md §3`.

### Relations cross-curated

Les entrées `curated/*.md` portent optionnellement un commentaire HTML `<!-- related: #anchor1, #anchor2 -->` immédiatement sous leur titre, listant les ancres thématiquement liées (toutes catégories confondues, max 5). Maintenu **bidirectionnellement** par le master à la cure (étape 2-bis), avec validation opérateur interactive obligatoire (cf. §11-bis).

### Tags de proposition

À la fin de chaque session, l'agent peut proposer des enrichissements via tags appendés dans `daily/` :

- **`[agent][propose-curated:<file>]`** — `<file>` ∈ `{decisions, idioms, bugfixes, user-preferences}`. **Suffixe obligatoire** — un tag sans suffixe est rejeté par `/egoas-memory-cure`.
- **`[agent][propose-egoas-context]`** — pour règle transverse à promouvoir dans le bundle module. Filtre des 3 critères §11 appliqué à la cure.

### Propensions par agent (cibles principales)

| Agent | Cible principale | Cibles secondaires |
|---|---|---|
| analyste | decisions, user-preferences, bugfixes | egoas-context |
| pm | decisions | user-preferences, egoas-context |
| architecte | **decisions** (premium) | idioms, egoas-context |
| dev | **idioms** (premium) | bugfixes, egoas-context |
| recetteur | **bugfixes** (premium) | idioms, egoas-context |
| archiviste | les 4 (vue globale) | **egoas-context** (premium) |

---

## §Modes — Modes opératoires standardisés

Tous les agents et workflows exposent deux modes d'exécution :

### Interactif (défaut)

L'agent annonce, demande validation aux soft gates, attend l'arbitrage opérateur sur les choix structurels. Style adapté à `egoas_verbosity` (`beginner` détaillé / `advanced` concis).

### Headless (`--headless` / `-H`)

- **Complexité ≤ 2** : exécution sans validation opérateur. Hypothèses marquées `⚠️ HYPOTHÈSE` dans les livrables, non bloquantes.
- **Complexité ≥ 3** : **refus systématique** — message clair pointant le mode interactif. Règle imposée par master et chaque porte directe productive. Raison : les choix d'archi en niv ≥ 3 méritent l'humain dans la boucle (ADN egoas — pas de système 100 % autonome).

### Spécificités à conserver dans les briefs

- **dev** : jamais de `copy_to_source.ps1` en headless (étape opérateur explicite obligatoire).
- **archiviste** : jamais de MàJ docs transverses (`_egoas/docs/*.md`) en headless (impact workspace-wide).
- **`/egoas-fix-bug`** : jamais de posting ticket en headless — le draft `ticket-comment.md` reste en fichier pour copie manuelle.
- **`/egoas-doc-to-md`** : conflits de nom dans `_egoas/docs/` résolus par suffixage timestamp (jamais d'écrasement silencieux).
- **`/egoas-memory-cure`** : promotions auto avec score de confiance ≥ 3 ; archivage selon `egoas_archive_action` ; propositions egoas-context jamais auto-appliquées (bump version toujours manuel).

---

## §AP — Anti-patterns universels

Ces anti-patterns sont **transverses** : tout agent les viole identiquement. Les briefs gardent uniquement les anti-patterns **propres à leur rôle**.

| Anti-pattern | Règle violée | Conséquence |
|---|---|---|
| Rendu de main sans MàJ `state.yaml` | §0-bis livrables vs transcript | Reprise via `/egoas-continue` cassée — info perdue |
| Sortie de `{project-root}` (lecture `C:\Program Files\`, registre, env système) | §0-ter containment workspace | Perte reproductibilité, surface d'attaque |
| Résolution d'un placeholder `{...}` par heuristique de nom | §0 curiosité active | Cas mal placé |
| Lecture partielle de `egoas-context.md` (cache Read tronqué) puis avancée | §0 + §10 | Avancée sur règles devinées — violations en cascade |
| Zone de flou traitée comme permission implicite | §0 curiosité active | Décision sans validation opérateur, dérive scope |
| Modification d'une source du projet directement (sans `workfiles/`) | §6 copy-before-modify | Pollution VCS, pas de rollback, pas de backup |
| Écriture dans `curated/*.md`, `index.md` ou `cure-log.md` hors `/egoas-memory-cure` | §M Memory contract | Mémoire workspace incohérente |
| Utilisation de `--no-verify` git, `git reset --hard` non demandé, suppression silencieuse | §10 refus raccourcis destructifs | Perte de travail, contournement signatures |
| Hardcode d'URL/token externe dans un livrable | §13 intégrations | Fuite info interne, casse changement env |
| Commit VCS automatique | §5 VCS manuel | Violation pacte opérateur (commits = humains uniquement) |
| Lancement/exécution en autonomie d'un cas niv ≥ 3 sans validation opérateur | ADN egoas / §Modes | Risque LLM non rattrapé |
| Proposition / planification / demande de **tests E2E ou framework QA** sans qu'`integrations.yaml > testing.framework` ne l'active | §AP | Le projet par défaut **ne possède pas de framework de test**. L'analyste ne suggère pas, le pm ne planifie pas en story, le recetteur ne demande pas. Vérifications de non-régression : diff byte-identique manuel + bench perf chiffré. |
| Restitution opérateur **sans tableau** (≥ 3 items en prose), **sans identifiants explicités**, **sans action icône**, **sans liens markdown** | §R | Lisibilité dégradée |

---

## §P — Pipeline standard A-B-C par niveau de complexité

Table de référence pour `/egoas-agent-sitia` (orchestré) et les workflows productifs (`/egoas-fix-bug`, `/egoas-refactor`, `/egoas-dev`).

| Niv | Phase A — Analysis + Planning | Phase B — Solutioning | Phase C — Review + clôture |
|---|---|---|---|
| **1** Trivial | `case-brief.md` minimal, analyste skippée | `bmad-quick-dev`, pas d'epics | `bmad-code-review` rapide, `final.md` optionnel |
| **2** Mineur | `case-brief.md`, analyste light | `bmad-quick-dev`, pas d'epics | 3 couches `bmad-code-review` + 6 axes compliance, `final.md` court |
| **3** Moyen | + `product-brief.md` + `PRD.md` succinct + `architecture.md` autonome | `bmad-quick-dev` guidé par archi | + `bmad-review-edge-case-hunter` + PRD compliance, `final.md` complet **obligatoire** |
| **4** Important | Full PRD + `architecture.md` (validation grands choix) + `bmad-create-epics-and-stories` + `bmad-sprint-planning` + gate `bmad-check-implementation-readiness`. `bmad-advanced-elicitation` proposé | `bmad-create-story` → `bmad-dev-story` **par story**, status `review` | `bmad-code-review` **par story** → `review-change-story-{slug}.md` |
| **5** Systémique | + plusieurs epics possibles, `bmad-advanced-elicitation` systématique | dev-story par story / par epic | + `bmad-retrospective` **par epic** → `retrospective-epic-{slug}.md` |

### Agents impliqués par niveau

| Niv | analyste | pm | architecte | dev | recetteur | archiviste |
|---|---|---|---|---|---|---|
| 1 | skip | skip | skip | quick-dev | review rapide | optional |
| 2 | light | court | skip | quick-dev | 3 couches + 6 axes | court |
| 3 | full | PRD succinct | autonome | quick-dev guidé | + PRD compliance | obligatoire |
| 4 | full + research | PRD + epics + sprint | grands choix + cross-composant | story-by-story | par story | obligatoire |
| 5 | + élicitation | + plusieurs epics | + élicitation | epic-by-epic | + retrospective par epic | + shard si long |

### Critères aggravants (montent le niveau)

- **Code partagé cross-composant** touché → +1 (au moins niv 4)
- **Nouveau pattern** non documenté dans `curated/idioms.md` → +1 (au moins niv 3)
- **Risque sur composant critique** (auth, transport, persistance) → +1
- **Multi-composant** (cross-projet) → +1 (au moins niv 4)
- **Doute sur la cotation** → tirer vers le **haut**

---

## §T — Termination contract

À la fin de chaque session ou de chaque étape rendue à un autre agent, **tout agent egoas** vérifie :

1. **`{slug}/state.yaml` MàJ** — `current_phase`, `current_step`, `last_agent`, `last_updated` (ISO timestamp), `resume_hints.next_agent`, `resume_hints.required_inputs`. Règle d'or §0-bis non-négociable.
2. **Daily entry** appendée dans `{egoas_memory_folder}/daily/YYYY-MM-DD.md` avec tag `[agent]` ou `[skill]`.
3. **Propositions taggées** émises si pertinent (cf. §M).
4. **`_journal.md` append** (`{egoas_output_folder}/_journal.md`) — réservé à **archiviste** (clôture de cas après `final.md`) et **master** (cure-mémoire). **Append-only**, jamais de réécriture.

### Vérification croisée

master vérifie aux **transitions de phase** que `state.yaml` est cohérent avec les livrables physiquement présents.

### Vocabulaire `current_step`

| Valeur | Sens |
|---|---|
| `intake-done` | master a fini intake + cotation |
| `analyste-done` | analyste a livré case-brief (+ optionnels) |
| `pm-done` | pm a livré product-brief + PRD (+ epics/stories niv ≥ 4) |
| `architect-done` | architecte a livré architecture.md |
| `phase-a-ready-for-gate` | Tous livrables Phase A produits — prêt pour `bmad-check-implementation-readiness` |
| `pm-readiness-gate-ok` | Gate readiness validé, prêt Phase B |
| `dev-story` | dev en cours sur une story (niv ≥ 4) |
| `review` | recetteur en review |
| `archiviste-done` | archiviste a livré final.md |
| `done` | Cas clos |

---

## §R — Restitution opérateur

> **Contrat partagé.** Toute restitution agent → opérateur en fin d'étape suit ces règles.

### R.1 — Tableaux markdown obligatoires dès 3 items

Toute énumération de **≥ 3 items** présentée à l'opérateur doit être un tableau markdown avec colonnes explicites.

### R.2 — Identifiants explicités à la première occurrence

Tout identifiant raccourci (`H1`, `Q3`, `FR-XX-04`, etc.) est **explicité à sa première occurrence**.

### R.3 — Action explicite avec icône en fin de restitution

Toute restitution se termine par un **bloc d'action standardisé** :

| Icône | Statut | Sens |
|---|---|---|
| 🟢 | **GO** | Tout est validé, l'agent suivant peut démarrer |
| 🟡 | **VALIDATION** | Décisions à confirmer avant de continuer |
| 🔴 | **BLOQUÉ** | Manque info opérateur ou incohérence détectée |
| ⚪ | **INFO** | Restitution sans demande d'action |

### R.4 — Liens markdown vers les livrables systématiques

Toute mention d'une décision, hypothèse, exigence, ou risque dans la restitution **doit être un lien** vers le fichier+ancre où elle vit.

Format : `[Q3 (8 axes paramétrables)](PRD.md#0-tranchage-des-questions-ouvertes-q1-q8)`.

### R.5 — Synthèse 3 niveaux pour restitutions longues

Toute restitution de fin de step pour un livrable substantiel (PRD, architecture, sprint-status) propose 3 niveaux de lecture :

1. **TL;DR** (3 lignes max)
2. **Détail** — tableaux + liens vers livrables
3. **Action** — bloc icône R.3

---

## 1. Workspace obligatoire

```
{project-root}\
├── {sources du projet}\                  Code source — structure libre, dépend du projet
├── _bmad\                                Instance BMad partagée (config, scripts)
├── _bmad-output\                         Outputs BMad génériques
├── _egoas\                                 Filesystem propre au module egoas
│   ├── egoas-context.md                    Ce fichier (copié depuis le bundle module au setup)
│   ├── integrations.yaml                 Config intégrations externes (non-secrets)
│   ├── integrations.user.yaml            Secrets intégrations (gitignore)
│   ├── egoas-court\                        {egoas_output_folder} — livrables par cas actifs
│   │   └── {slug}\
│   │       ├── state.yaml                État du pipeline (§0-bis)
│   │       ├── *.md                      Livrables par phase
│   │       ├── workfiles\                Copie éditable
│   │       └── backups\                  Snapshot byte-pour-byte de la source au moment du copy_from_source
│   ├── archives\                         Cas archivés (rotation paramétrable)
│   │   ├── index.md                      Index léger
│   │   └── YYYY-MM_conversion\           Lots mensuels d'archivage
│   ├── memory\                           {egoas_memory_folder}
│   │   ├── index.md                      Index sémantique
│   │   ├── cure-log.md                   État de cure (master + opérateur uniquement)
│   │   ├── staleness.md                  Tracker last_cited_at par anchor (master uniquement)
│   │   ├── daily\                        Logs quotidiens append-only
│   │   └── curated\                      Mémoire curée (decisions/idioms/bugfixes/user-preferences)
│   ├── docs\                             Documentation à destination du LLM
│   ├── hooks\                            Hooks runtime egoas
│   └── scripts\                          Scripts utilitaires (build, copy)
└── CLAUDE.md                             Instructions racine (override auto-memory natif)
```

### Vocabulaire générique

| Terme | Sens |
|---|---|
| **Branche** | Branche VCS (git/svn/hg) — typiquement `master`/`main`/`feature/*`/`hotfix/*` |
| **Composant** | Sous-projet du workspace (ex : `server`, `client`, `cli`, `installer`) |
| **Workspace root** | `{project-root}` — racine absolue du projet |
| **`{source-root}`** | Sous-arbre du projet contenant le code source — structure libre |

**Règle** : les agents `egoas-*` ne supposent jamais la branche cible — ils demandent confirmation ou lisent le ticket pour déduire.

---

## §1-bis. Structure interne d'un slug (convention obligatoire niv ≥ 3)

> Les slugs niv 3-5 produisent 10-30 livrables hétérogènes (recherches, PRD, stories, code, état pipeline). À plat dans `{slug}/` la lecture est noyée. Convention : **4 sous-dossiers thématiques numérotés** + `INDEX.md` racine.

### Arborescence cible

```
{egoas_output_folder}/{slug}/
├── INDEX.md                  🗺️ Table des matières du slug (icônes + tableaux)
├── 00-pipeline/              🧭 État pipeline (méta — lu par /egoas-continue, master, recetteur)
│   ├── state.yaml
│   ├── sprint-status.yaml    (niv ≥ 4)
│   └── gate-readiness.md     (post-readiness gate)
├── 01-discovery/             🔍 Phase A discovery (analyste + researches)
│   ├── case-brief.md         ← exception : voir note ci-dessous
│   ├── research-*.md
│   ├── *-analysis.md
│   ├── decisions-brainstorming.md
│   ├── brainstorming-fiches.md
│   └── implementation-decisions.md
├── 02-planning/              📋 Phase A planning (pm + architecte)
│   ├── product-brief.md      (niv ≥ 2)
│   ├── PRD.md
│   ├── architecture.md       (niv ≥ 3)
│   └── epics.md              (niv ≥ 4)
├── 03-execution/             📦 Phase B execution (dev + recetteur)
│   ├── stories/story-*.md    (niv ≥ 4)
│   ├── reviews/review-*.md   (niv ≥ 4 Phase C)
│   └── retrospective-*.md    (niv 5 Phase C)
├── workfiles/                💻 Code (existant — ne change pas)
├── backups/                  💾 Snapshots copy_from_source (existant)
└── final.md                  ✅ Synthèse archiviste (Phase C clôture)
```

### Note `case-brief.md`

Bien que produit par l'analyste (Phase A discovery), `case-brief.md` est un **livrable charnière** qui structure le travail downstream. Convention : il vit dans **`01-discovery/`** (créateur) mais est explicitement listé en première position du `INDEX.md`.

### Modulation par complexité

| Niv | Sous-dossiers actifs |
|---|---|
| 1-2 | Pas de sous-dossiers — tout à plat (peu de livrables, lisible) |
| 3 | `00-pipeline/` + `01-discovery/` + `02-planning/` + INDEX.md |
| 4-5 | Tous les sous-dossiers + INDEX.md + `final.md` à la clôture |

### Responsabilités par agent

| Agent | Écrit dans |
|---|---|
| **analyste** | `01-discovery/` (case-brief, researches, brainstormings, fiches, implementation-decisions) |
| **pm** | `02-planning/` (product-brief, PRD, epics) + `03-execution/stories/` (stories niv ≥ 4) + `00-pipeline/sprint-status.yaml` |
| **architecte** | `02-planning/architecture.md` + co-validation `00-pipeline/gate-readiness.md` |
| **dev** | `workfiles/` (code) + `00-pipeline/state.yaml` (MaJ) + `00-pipeline/sprint-status.yaml > stories_progress` |
| **recetteur** | `03-execution/reviews/review-*.md` + `00-pipeline/state.yaml` (verdict) |
| **archiviste** | `final.md` racine + `03-execution/retrospective-*.md` (niv 5) |
| **master** | Crée la structure à l'intake + maintient `INDEX.md` à jour aux transitions de phase |

### INDEX.md — gabarit

`INDEX.md` est créé par **master à l'intake** et mis à jour aux **transitions de phase**. Format :

1. Header avec slug + niv + état Phase + repo produit (si pertinent)
2. Arborescence ASCII résumée
3. Une section par sous-dossier (`🧭 00-pipeline`, `🔍 01-discovery`, etc.) avec table `📄 Fichier | Rôle`
4. Section `📦 03-execution` avec table stories `Fichier | Story | Statut | Composant | Notes`
5. Section `💻 workfiles` avec table composants `Composant | Status build | Notes`
6. Section `⚡ Reprise rapide` avec table `Besoin | Commande`

**Icônes standardisées** :
- 🧭 pipeline · 🔍 discovery · 📋 planning · 📦 execution · 💻 code · 📊 bench · 🗺️ index · ✅ final
- Statuts story : 🟢 review · ⚪ draft · ⚫ placeholder · ✅ done · 🟡 blocked
- Action : 🟢 GO · 🟡 VALIDATION · 🔴 BLOQUÉ · ⚪ INFO

### Liens markdown — ancrage relatif

Tous les liens internes au slug suivent **chemin relatif depuis `{slug}/`** :
- Depuis racine slug (INDEX.md, final.md) : `[X](01-discovery/X.md)`
- Depuis sous-dossier (PRD.md, architecture.md) : `[X](../01-discovery/X.md)`
- Depuis stories (`03-execution/stories/`) : `[X](../../02-planning/X.md)`
- Depuis workfiles (README.md interne) : `[X](../02-planning/X.md)`

### Résolution `state.yaml` par les skills

Notation `{slug}/state.yaml` dans les briefs des skills = **chemin logique**. Résolution physique selon complexity du cas :
- Niv 1-2 : `{slug}/state.yaml` (racine slug, structure flat)
- Niv ≥ 3 : `{slug}/00-pipeline/state.yaml` (sous-dossier numéroté)

Les skills qui scannent un workspace sans connaître la complexity à l'avance (ex `/egoas-continue`, `/egoas-roadmap`) appliquent un **dual-structure read** : try `{slug}/00-pipeline/state.yaml` first, fallback `{slug}/state.yaml`. Si les deux présents (transition incomplete) → utiliser `00-pipeline/` canonique + warn opérateur.

### Migration d'un slug existant à plat

Pour un slug existant flat → restructuré : `mv` dans les sous-dossiers + `sed` sur les patterns de liens. Toujours scanner après : `grep -nE "patterns" {slug}/**/*.md` doit retourner 0 lien cassé.

---

## 2. Barème de complexité 1-5 (figé)

**Non paramétrable**. Mise à jour possible uniquement via version du module.

| Niv | Nom | Signaux typiques |
|---|---|---|
| **1** | **Trivial** | Typo, 1 ligne, fix évident, renommage ciblé, ajout log, commentaire |
| **2** | **Mineur** | Petit fix multi-fichiers, ajout option simple, refactor local < 5 fichiers |
| **3** | **Moyen** | Feature modeste, refactor ciblé, bugfix root-cause complexe, touche plusieurs modules |
| **4** | **Important** | Feature de fond, refactor transverse (code partagé), composition multi-composants, évolution archi |
| **5** | **Systémique** | Refonte archi cœur, nouveau sous-système, migration systémique transverse |

### Critères d'arbitrage

- **Nombre de fichiers touchés** : ≤ 3 → tirer vers bas ; ≥ 10 → tirer vers haut
- **Impact cross-composant** : touche le code partagé → tirer vers haut
- **Nouveauté archi** : pattern nouveau → ≥ 3 automatiquement
- **Risque régression** : composant critique (auth, transport, persistance) → tirer vers haut
- **Temps estimé** : < 30 min → 1-2 ; 30 min-2 h → 3 ; 2 h-1 j → 4 ; > 1 j → 5

**En cas de doute, tirer vers le haut.** Plus de planning vaut mieux que pas assez.

---

## 5. VCS hygiene

### Driver configurable

Le driver VCS du projet est déclaré dans `_egoas/integrations.yaml > vcs.driver` (`git` par défaut, autres : `svn`, `hg`, `none`). Le hook `pre-tool-use/svn-commit-guard.py` lit cette valeur pour activer ses garde-fous.

### Règle stricte — pas de commit auto par les agents

Quel que soit le driver actif, les commits / push / opérations destructives sont **gérés manuellement par l'opérateur**. Les agents egoas ne **commit jamais** automatiquement les sources du projet.

- Opérations de **lecture** (status, log, diff, info) — autorisées sans restriction.
- Opérations **destructives ou publiantes** (commit, push, reset --hard, delete, revert non demandé) — **bloquées par le hook `svn-commit-guard.py`** sauf demande explicite opérateur exécutée hors agent.
- Format commit suggéré configurable via `vcs.commit_format` (ex : `'#{ticket} - {description}'`).

### Règle pour le repo de l'infra workspace (`_egoas/`, `_bmad/`, etc.)

Si l'opérateur versionne son infra egoas dans un repo dédié distinct du repo source, les commits sur ce repo sont **autorisés** par convention (le repo n'est pas le code du projet). Ne pas confondre les deux scopes.

**Jamais** de `--no-verify`, `-c commit.gpgsign=false` ou bypass signatures sans demande explicite opérateur.

---

## 6. Copy-before-modify + encoding

Les sources du projet sont **lues, jamais écrites directement** par un agent. Tout travail qui modifie des fichiers se fait dans `{project-root}/_egoas/egoas-court/{YYYY-MM-DD_slug}/workfiles/`.

### Workflow

Binôme `_egoas/scripts/` : **`copy_from_source.ps1` (aller)** + **`copy_to_source.ps1` (retour)**.

1. **Aller** (source → workfiles) via `copy_from_source.ps1 -Src <path> -Slug <slug>`. Produit **deux artefacts** :
   - `{case}/workfiles/<rel>` — copie éditable
   - `{case}/backups/<rel>` — **snapshot byte-pour-byte** de la source au moment de la copie
2. **Travailler** dans `workfiles/` : `Write`/`Edit` libres.
3. **Retour** (workfiles → source) via `copy_to_source.ps1 -Slug <slug>` — **sur demande opérateur uniquement**.
4. **Rollback** : copier `{case}/backups/<rel>` vers le path source — l'état pré-cas est restauré byte-pour-byte.

**Pas de one-liner shell inline** — il rate le backup.

### Encoding configurable

Par défaut, `copy_from_source.ps1` et `copy_to_source.ps1` opèrent en **byte-faithful UTF-8**. Si le projet impose un encoding différent (CP1252, ISO-8859-1, etc.) ou un EOL spécifique (CRLF), déclarer dans `_egoas/integrations.yaml > project.encoding` et `project.eol`. Les scripts de copie appliquent alors :

- Copie source → workfiles : décodage de l'encoding projet vers UTF-8 (le backup conserve les bytes d'origine)
- Copie workfiles → source : encodage UTF-8 vers l'encoding projet + conversion EOL si configurée

### Modification d'`Edit` sur fichier projet en encoding non-UTF-8

**Jamais d'`Edit`** direct sur un fichier source en encoding non-UTF-8 (l'outil l'interprète comme UTF-8 et corrompt). Toujours passer par le binôme copy_from_source / copy_to_source.

`_bmad-output/` et `_egoas/` restent en **UTF-8 strict** — pas de conversion.

---

## 9. Build de vérification

Après toute modification de code, **builder le composant cible** et confirmer compilation sans erreur.

**Canal recommandé** : `{project-root}/_egoas/scripts/build_project.ps1 -Component <name>` — build ciblé piloté par `_egoas/integrations.yaml > build_drivers.<component>` ou `build.command`. Les agents egoas l'utilisent **par défaut**.

**Règles** :

- Si build KO → **corriger immédiatement**. L'agent ne rend jamais la main sur build rouge.
- Si build impossible (env incomplet) → **signaler explicitement**. Pas de "OK" silencieux.
- **Sensibilité du code partagé** : toute modif impose un build de **tous les composants impactés** (liste donnée par l'architecte) — séquencer `build_project.ps1` pour chacun, puis agréger les verdicts.

---

## 9-bis. Edit ciblé vs Write full rewrite

Quand un agent modifie un fichier **qui existe déjà**, il choisit l'outil selon la **nature du changement**, pas par habitude. Objectif : **traçabilité maximale** des diffs (VCS), **tokens output minimaux**, **zéro dérive silencieuse** sur les zones non visées.

### Règle de décision

| Cas | Outil | Justification |
|---|---|---|
| **Fichier nouveau** (création) | `Write` | Pas de source à préserver. |
| **Bugfix ≤ 5 lignes** | `Edit` ciblé (`old_string` → `new_string`) | Diff exact, byte-à-byte préservé ailleurs. |
| **Ajout feature** (nouvelle méthode, nouveau champ, nouvelle section doc) | `Edit` ciblé (1 ou plusieurs appels) | Insertion précise, préserve le reste. |
| **Renommage identifiant** | `Edit` avec `replace_all: true` | Exact, rapide. |
| **Correction typo / encoding** | `Edit` ciblé | Un `old_string` suffit. |
| **Refactor massif** (réorganisation fichier entier, split classes) | `Write` full rewrite | Le diff est massif par nature. |
| **Migration structurelle** (transformation profonde) | `Write` full rewrite | Chaque ligne peut changer. |

### Seuil quantitatif

**Règle de basculement `Edit` → `Write`** : si le changement réécrit **≥ 50 % des lignes** du fichier, préférer `Write`. Sinon, `Edit`.

### Par défaut : `Edit` ciblé

En cas de doute, **choisir `Edit`**. Un `Edit` qui échoue (parce que `old_string` n'est pas unique ou introuvable) est un **bon signal** : il force l'agent à relire le code et à cibler précisément.

### Rôle du recetteur en review

Dans sa review, le recetteur **vérifie la proportionnalité** :
- Si le diff montre un `Write` full rewrite alors que la story ne demandait qu'un bugfix localisé → **flag suspect** : *« dérive potentielle, full rewrite non justifié par la demande »*.
- Si le diff montre des modifs sur des zones non listées dans la story → **flag** : *« changements hors scope détectés »*.

---

## 10. Règles transverses divers

### Ordre de traitement multi-fichiers

Quand une tâche touche plusieurs fichiers liés, traiter les éléments **sans dépendance en premier** (feuilles de l'arbre de dépendances). **Pas de validation intermédiaire au sein d'un lot** — revue à la fin.

### Cache Read du harness Claude Code

Si un `Read` est refusé par *« File unchanged since last read »*, préférer dans l'ordre :

1. **Se référer au contenu déjà lu** dans le contexte.
2. **`Grep -n` ciblé avec `-A`/`-B`/`-C`** pour retrouver une ligne précise.
3. **`Read` avec `offset`/`limit` différents**.
4. **`Bash: sed -n '<start>,<end>p' <file>`** ou `Bash: cat <file>` en dernier recours.

**Règle non-négociable** : si l'agent détecte qu'il **n'a pas** le contenu en mémoire (première lecture, section jamais chargée, read tronqué à ligne 1), il **doit** obtenir le contenu complet avant d'avancer. **Deviner à partir d'un extrait partiel = violation de la curiosité §0**.

### Lecture des templates à jour

Quand un agent référence un **template** (`final-template.md`, `case-brief-template.md`, `prd-template.md`, `architecture-template.md`, `intake-template.md`), il **lit le fichier source à jour** dans `_egoas/docs/`. Il ne cite jamais une structure de mémoire — risque de divergence avec la version réelle.

### Convention opérateur → proposition curated automatique

Quand l'opérateur fournit en session une **convention** projet (nommage, idiome, format), l'agent qui reçoit l'info **enregistre automatiquement** une proposition `[propose-curated:idioms]` (ou `:decisions` selon la nature) dans son `daily/` en fin de session. La cure suivante l'arbitrera.

### Liens markdown relatifs vers fichiers du workspace

Tout chemin de fichier dans un livrable, s'il pointe vers un fichier réel du workspace, doit être un **lien markdown relatif** depuis le dossier `egoas-court/{slug}/`.

✅ Bon : `[`src/Server/Server.cs`](../../../src/Server/Server.cs)`
❌ Pas : `src/Server/Server.cs` (chaîne sans lien).

### Journal global `_journal.md` (append-only)

`{egoas_output_folder}/_journal.md` est le **journal append-only** de toutes les opérations egoas traçables de manière transverse.

Responsabilités :

| Qui | Quand | Format ligne |
|---|---|---|
| **archiviste** | À chaque clôture de cas après production de `final.md` | `\| YYYY-MM-DD \| {slug} \| {complexity} \| {type} \| archiviste (clôture) \| {verdict + synthèse 1 ligne} \|` |
| **master** (`/egoas-memory-cure`) | À chaque cure effectuée | `\| YYYY-MM-DD \| YYYY-MM-DD_memory-cure \| 1 \| memory-cure \| master \| N cas archivés, M propositions curated, P propositions egoas-context en attente \|` |

Autres agents **n'écrivent pas** dans ce fichier.

### Refus des raccourcis destructifs

- Pas de `--no-verify` (git).
- Pas de revert sans demande.
- Pas de suppression de fichiers non listés.
- Pas de `git reset --hard` non demandé.
- Pas de bypass encoding ou signatures.

### Documentation à consulter

Le contenu de `_egoas/docs/` est **spécifique au projet** — aucune liste imposée par le module. Quelques fichiers typiquement présents (à créer par le projet) : `glossary.md` (terminologie), `coding-style.md` (conventions de code), `architecture-overview.md` (vue système). Le module shippe uniquement les **templates** (`*-template.md`) et les docs de pattern (`integrations-modes.md`, `tracker-integration-pattern.md`).

---

## 11. Ce qui n'est PAS dans ce document

- **Décisions d'archi spécifiques au projet** → consulter `curated/decisions.md` (mémoire workspace).
- **Idiomes et patterns découverts en session** → consulter `curated/idioms.md`.
- **Bugfixes marquants** → consulter `curated/bugfixes.md`.
- **Préférences opérateur** (style, verbosité, formulation) → consulter `curated/user-preferences.md`.

Ce document (`egoas-context.md`) contient uniquement les **règles stables et foundational** partagées par tous les workspaces et tous les projets hôtes. Il n'évolue qu'avec une version du module.

### Critère dur de promotion vers `egoas-context.md`

Une proposition `[propose-egoas-context]` n'est acceptée dans ce bundle **que si elle cumule les 3 critères** :

1. **Transverse** : s'applique à tous les cas, indépendamment du type de tâche (refactor / bug / dev / migration / compose) et du sous-système.
2. **Règle du jeu** : nature workflow / encoding / orchestration / comportement inter-agents. Pas une règle de production projet, pas un idiome de code, pas un fix de bug.
3. **Non remplaçable par consultation ponctuelle** : la règle doit être connue *avant* de démarrer une tâche, pas découvrable au fil de l'eau via `memory/index.md`.

master score chaque critère **1-10** (avec justification 1 ligne par critère) lors de l'étape 5 du pipeline `/egoas-memory-cure`. Verdict : **somme ≥ 24/30 → GO** ; **< 24/30 → REJECT** + reformulation en `[propose-curated:<file>]`.

Raison : `egoas-context.md` est lu à l'activation de **chaque** agent. Chaque ligne ajoutée coûte des tokens à tous les agents, toutes les sessions, à vie. Le ticket d'entrée est cher.

Exemples :
- ✅ « Tout agent doit mettre à jour `state.yaml` avant de rendre la main » → transverse + règle du jeu + à connaître avant démarrage. OK.
- ✅ « Dates ISO `YYYY-MM-DD` partout » → règle de forme transverse. OK.
- ❌ « Convention de docstring obligatoire sur tout code public » → règle de production, pertinente seulement quand on touche du code. Va dans `curated/user-preferences.md`.
- ❌ « Suppression d'un appel debug si une trace équivalente existe » → règle de production spécifique. Va dans `curated/decisions.md`.

---

## 11-bis. Invariants assumés du système mémoire

> Ces 7 choix sont **assumés** : ils constituent l'identité éditoriale du module egoas.

### Sole-writer master (`curated/`, `index.md`, `cure-log.md`)

Un seul agent (`egoas-agent-sitia`) écrit dans `curated/*.md`, `memory/index.md`, `memory/cure-log.md`. Tous les autres agents passent par des tags `[agent][propose-curated:<file>]` ou `[agent][propose-egoas-context]` dans `daily/`.

### Cure en batch hebdomadaire (vs consolidation event-driven)

`/egoas-memory-cure` consolide le backlog `daily/` une fois par semaine. Pas de consolidation continue à chaque message ou à chaque session.

### Promotion vers `egoas-context.md` séparée de la promotion `curated/*.md`

Deux niveaux de mémoire partagée distincts :
- `curated/*.md` — mémoire **workspace** (un par projet hôte), promue par cure depuis `daily/`.
- `egoas-context.md` — mémoire **bundle module** (shippée avec egoas, lue par tous les agents au démarrage), promue par bump version après filtre 3-critères §11.

### Validation lot-par-lot opérateur (mode interactif)

En mode interactif, master présente chaque proposition curated à l'opérateur (« Promouvoir dans `curated/idioms.md` ? oui / non / reformuler »). En mode headless, deux scores cohabitent : **`propose-curated`** → score de confiance ≥ 3 ; **`propose-egoas-context`** → score numérique 3-critères avec somme ≥ 24/30. Aucune des deux mécaniques ne déclenche de bump version automatique — celui-ci reste opérateur.

### Split `cure-log.md` (état) ≠ `index.md` (sémantique)

Deux fichiers distincts dans `_egoas/memory/` :
- `index.md` — index sémantique 30-100 lignes, lu par **tous** les agents à l'activation.
- `cure-log.md` — état opérationnel (date dernière cure, jobs post-cure), lu par **master + opérateur uniquement**.

### Tags de proposition inline dans `daily/*.md`

Le format `[agent][propose-curated:type]` ou `[agent][propose-egoas-context]` est inline dans le markdown des daily logs. Pas d'API typée séparée, pas de frontmatter dédié.

### Workflow opérateur complet

master → agent de phase (analyste / pm / architecte / dev / recetteur / archiviste) → `daily/YYYY-MM-DD.md` → `/egoas-memory-cure` → `curated/*.md` → bump version module → `egoas-context.md`.

### Conséquence pratique pour les agents

Pendant une session, **ne pas** :
- proposer de remettre en cause le sole-writer master,
- proposer de passer la cure en event-driven,
- promouvoir directement dans `curated/` ou `egoas-context.md` sans passer par les tags + cure,
- supposer qu'un autre framework ferait mieux sans mesurer le coût opérateur egoas.

Toute remise en cause de ces invariants relève d'une session `/zwd-module-builder` explicite, avec preuve empirique d'insuffisance.

---

## 12. Stratégie de recherche historique

Quand un agent a besoin d'une règle de production, d'un idiome connu, d'un bugfix similaire ou d'une décision passée, il applique cette **hiérarchie stricte** (du plus rapide au plus lourd) :

1. **claude-mem** — `mcp__plugin_claude-mem_mcp-search__timeline`, `smart_search`, `get_observations`. Index global automatique, le plus rapide. Toujours premier pour retrouver un *cas passé similaire*.

2. **`{egoas_memory_folder}/index.md` + lookup ciblé dans `curated/`** — **charge paresseuse** du savoir distillé. L'agent lit **d'abord** `memory/index.md` (index sémantique plafonné, ~100 lignes max). Il **n'ouvre jamais `curated/*.md` entier à l'activation**. Protocole :

    1. Extraire 2-5 mots-clés depuis la tâche reçue.
    2. Filtrer `memory/index.md` par mots-clés → obtenir 0-N triplets `(tag, fichier#anchor, keywords)`.
    3. Pour chaque match pertinent, Read ciblé sur `curated/<file>.md` en pointant l'anchor.
    4. Si aucun match → **pas de lecture curated**. L'agent procède par curiosité active (cf. §0).

    Format `memory/index.md` maintenu par `/egoas-memory-cure` :
    ```markdown
    # Index mémoire curée — recherche sémantique

    ## Decisions (curated/decisions.md)
    - <tag> | #<anchor> | <mots-clés>
    ...

    ## Idioms (curated/idioms.md)
    ...

    ## Bugfixes (curated/bugfixes.md)
    ...

    ## User-preferences (curated/user-preferences.md)
    ...
    ```

3. **`{egoas_output_folder}/`** — cas **actifs** (non archivés). Scan direct autorisé car quantité bornée par la rotation.

4. **`{project-root}/_egoas/archives/index.md`** — index des cas archivés. Lu seulement si les 3 niveaux précédents n'ont rien donné. Puis charge **sélectivement** un ou deux cas pertinents.

**Règle stricte** : **ne jamais scanner `{project-root}/_egoas/archives/` intégralement.** Toujours passer par `index.md`.

### Archivage paramétrable

Le déplacement `egoas-court/` → `archives/` est piloté par 3 variables de config opérateur :

| Variable | Valeurs | Défaut | Sens |
|---|---|---|---|
| `egoas_archive_policy` | `never` / `monthly` / `by_age_days` / `manual` | `by_age_days` | Stratégie de rotation |
| `egoas_archive_age_days` | int | `60` | Âge (jours) au-delà duquel un cas clos est candidat |
| `egoas_archive_action` | `auto` / `suggest` | `suggest` | Déplacement automatique ou suggestion à valider |

Le déclenchement se fait dans `/egoas-memory-cure`. Un cas **non terminé** (`state.yaml.current_phase != done`) n'est **jamais** archivé.

---

## 13. Intégrations externes — principe d'abstraction

**Règle critique** : aucun endpoint, URL, identifiant externe ou credential n'est jamais **hardcodé** dans un SKILL.md, un brief d'agent, ou un livrable de session. Tout passe par :

- **`{project-root}/_egoas/integrations.yaml`** — config non-secrets
- **`{project-root}/_egoas/integrations.user.yaml`** — secrets (tokens), **gitignore obligatoire**

**Exception unique** : `/egoas-setup` peut mentionner une URL d'exemple dans ses messages opérateur — indication d'entrée, pas hardcode de config.

**3 modes d'accès supportés** : `playwright` (défaut, pilote le navigateur opérateur) / `api` (HTTP + token) / `agentic` (MCP dédié).

📚 **Détails complets** : `_egoas/docs/integrations-modes.md`. Lecture à la demande lors d'intégration externe.

📚 **Pattern tracker (lecture ticket + posting commentaire)** : `_egoas/docs/tracker-integration-pattern.md`. Référencé par `/egoas-fix-bug`.

## Historique des versions

| Version | Date | Changements |
|---|---|---|
| `0.1.0` | 2026-04-30 | Première version stable du module egoas. Architecture orchestrator hub + portes directes : `egoas-agent-sitia` (porte d'entrée, complexity-driven 1-5), 6 agents wrappés sur BMad (`egoas-agent-{analyste, pm, architecte, dev, recetteur, archiviste}`), 10 workflows portes directes (`egoas-{dev, refactor, fix-bug, review, document, doc-to-md, memory-cure, help, setup, continue}`). Système mémoire `_egoas/memory/{daily, curated, index, cure-log, staleness}` avec cure hebdomadaire. 4 hooks runtime (svn-commit-guard, memory-tag-validate, restitution-lint, memory-cure-reminder). `CLAUDE.md` workspace override anti-leak auto-memory natif. |
| `0.1.1` | 2026-04-30 | Patch dev-tooling — SSoT module-manifest.yaml + sync-from-manifest.py + bump-version.ps1 + validate [7/7] sync drift. Aucun changement runtime workspace. |
| `0.1.2` | 2026-05-09 | Patch — promotion docs permanentes (workfiles/docs/ -> _egoas/docs/) via archiviste capability 10 + /egoas-document --promote-from-slug. Aucun changement runtime existant cassé. |
| `0.2.0` | 2026-05-10 | Minor — /egoas-roadmap (vue projet auto-generee) + promotion §1-bis structure interne slug + fix /egoas-continue dual-structure read. |
| `0.2.1` | 2026-05-10 | Patch documentation — README.md + dist/README.md + dist/install.md (sections install/update). |
| `0.2.2` | 2026-05-10 | Patch — /egoas-setup support BMad TOML (drop YAML legacy) + Python prerequis 3.7 -> 3.11 + tomlkit. |
| `0.2.3` | 2026-05-10 | Patch doc — neutralisation compteurs hardcodés obsolètes (11 workflows / 18 skills) dans 5 fichiers. |
| `0.3.0` | 2026-05-10 | Minor — /egoas-roadmap synchronizer markers HTML : 5 sections AUTO + 5 modes + path _egoas/roadmap.md. |
