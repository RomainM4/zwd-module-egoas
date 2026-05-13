---
name: egoas-memory-cure
description: 'Curation hebdomadaire de la mémoire partagée egoas + rotation des archives. Lancé typiquement le vendredi après-midi. Distille les daily/ → curated/*, déplace les cas clos anciens vers archives/YYYY-MM_conversion/, MàJ les 3 index. Invoque egoas-agent-sitia (seule autorisée à écrire dans curated/ et index). Porte directe du module egoas. Use when operator runs /egoas-memory-cure or says "cure la mémoire", "archivage hebdo".'
---

# /egoas-memory-cure — Curation hebdomadaire et rotation archives

**Porte directe** du module egoas, **non productive côté code**. Entretient la mémoire partagée du module : distillation `daily/` → `curated/*`, **rotation des archives** (`egoas-court/` → `archives/YYYY-MM_conversion/`), MàJ des 3 index.

**Cadence conseillée** : **vendredi après-midi** (variable `memory_cure_day` dans `_bmad/custom/config.toml` table `[egoas]`, défaut `friday`). Sitia affiche un rappel non bloquant au démarrage d'une session egoas si la dernière cure date de > 7 jours et qu'on est vendredi.

**Agent invoqué** : **egoas-agent-sitia uniquement**. C'est la **seule** agente autorisée à écrire dans `curated/*.md` et les trois `index.md`. Les autres agents ne font qu'ajouter des propositions taggées dans `daily/`.

**Pas de code produit**. Pas d'Amélie, pas de Clara, pas de Pauline.

## On Activation

Suivre le **contrat d'activation `egoas-context.md §A` étapes 1-1bis**. Étapes spécifiques memory-cure (Sitia déroge à la charge paresseuse §M : lit `curated/*.md` en entier pour vérifier non-duplication des promotions) :

1. **Lire la mémoire workspace complète** :
   - `{egoas_memory_folder}/index.md` — index sémantique
   - `{egoas_memory_folder}/cure-log.md` — date dernière curation + activité récente + post-cure jobs
   - `{egoas_memory_folder}/curated/*.md` — pour ne pas dupliquer
   - `{egoas_memory_folder}/daily/*.md` — entrées depuis la dernière cure (filtrage par date)

2. **Lire `_egoas/archives/index.md`** — pour éviter de ré-archiver des cas déjà archivés.
3. **Lire `_egoas/egoas-court/*/state.yaml`** — pour identifier les cas clos (`current_phase: done`) et leur âge.

## Pipeline

### Étape 1 — Scan des daily depuis dernière cure

Identifier tous les fichiers `daily/YYYY-MM-DD.md` postérieurs à `index.md > dernière curation`. Si c'est la première cure, tout `daily/` est considéré.

Extraire pour chaque daily :
- Entrées `[agent]` classiques (compte-rendu de session)
- **Entrées taggées `[agent][propose-curated:<file>]`** — candidats pour `curated/<file>.md`. Suffixe explicite obligatoire : `decisions` / `idioms` / `bugfixes` / `user-preferences`. Format sans suffixe (`[agent][propose-curated]` seul) considéré comme malformé → signalé en fin de cure.

Produire un premier rapport structuré dans `{egoas_output_folder}/{slug}/scan-report.md`.

**Note** : le hook PreToolUse `memory-tag-validate.py` capte au runtime la majorité des tags malformés (signal `warn()` non-bloquant). Le scan post-cure ci-dessus reste actif comme **deuxième ligne de défense** pour les rares cas qui passent au travers.

### Étape 1-bis — Détection des retrieval-misses

Pour chaque entrée `[agent][propose-curated:<file>]`, Sitia vérifie qu'**aucune anchor existante** dans `memory/index.md` ne couvre déjà la règle proposée. Heuristique :

1. Extraire le titre de la proposition (1ère ligne après le tag) et tokeniser : mots ≥ 4 caractères, accents/casse normalisés.
2. Pour chaque anchor de `index.md` :
   - Comparer les mots-clés de l'anchor (col 3) avec les tokens de la proposition.
   - Match candidat si **≥ 2 tokens communs**.
   - Match candidat aussi si **similarité Levenshtein normalisée du titre vs `tag` (col 1) ≥ 0.70**.
3. Si candidat retenu, enregistrer un **retrieval-miss** dans le log.

La détection est **heuristique**, pas oracle : la décision finale de fusion est humaine. Sitia liste les candidats dans le rapport, l'opérateur confirme ou refuse.

Si `_egoas/memory/retrieval-misses.md` n'existe pas et que ≥ 1 miss est détecté → créer le fichier avec le header de format puis append les lignes.

**Compteur P3** : 19 retrieval-misses cumulés cures C:\Ego_SVN 04-29 → 05-13 résolus via cross-curated relations (cure 05-13).

### Étape 2 — Distillation vers curated/

Pour chaque proposition `[agent][propose-curated:<file>]` :
1. Le **fichier cible est déterminé par le suffixe du tag**. Si tag malformé → liste dans `cure-report.md` section « Tags malformés à corriger », pas de devinette.
2. Vérifier non-duplication avec les entrées existantes du fichier cible (Grep sur mots-clés).
3. **Enrichissement claude-mem** (optionnel) : `mcp__plugin_claude-mem_mcp-search__smart_search` pour retrouver des observations connexes.
4. Produire un **draft d'entrée** en format cohérent avec les entrées existantes du fichier cible.

#### 2-bis. Détection des relations cross-curated

Pour chaque proposition validée à promouvoir, Sitia scan les ancres curated existantes pour identifier des relations thématiques candidates. Heuristique réutilisée de l'étape 1-bis.

Sitia présente à l'opérateur (mode interactif uniquement) :

```text
Nouvelle entrée à promouvoir : "..." → curated/idioms.md#<anchor>

Relations candidates détectées :
  1. curated/idioms.md#<other>
     Raison : 2 mots-clés communs (...)
     Confirmer la relation ? (oui / non / reformuler)
```

Limite dure : **max 5 relations par entrée**. Au-delà → propose un **regroupement**.

En **mode headless**, étape 2-bis **skippée** : aucune relation auto-créée.

**Compteur P3** : 13 relations cross-curated bidirectionnelles posées cure C:\Ego_SVN 05-13, résolvent fragmentation 62 idioms en clusters thématiques.

### Étape 3 — Validation (mode interactif) ou auto (headless)

- **Mode interactif** : Sitia présente chaque draft : *« Promouvoir dans `curated/idioms.md` ? (oui / non / reformuler) »*. L'opérateur valide lot par lot.
- **Mode headless** : score de confiance :
  - Score ≥ 3 → promotion auto
  - Score < 3 → **rejet** avec log dans `scan-report.md` pour cure manuelle future

### Étape 4 — Écriture curated/

Sitia **seule** ajoute les entrées validées dans `curated/*.md`. Format cohérent (horodaté, signature agent-source entre crochets, date de promotion).

#### Format des relations cross-curated

Pour chaque relation validée, écrire un commentaire HTML **immédiatement sous le titre** :

```markdown
## Pattern : ... {#<anchor>}
<!-- related: #<anchor1>, #<anchor2> -->

[corps de l'entrée...]
```

**Bidirectionnel** : éditer **les 2 entrées du couple**. Format de parsing : `<!-- related: #anchor1, #anchor2, #anchor3 -->`.

### Étape 5 — Rotation des archives

Selon `egoas_archive_policy` :

- **`never`** → skip.
- **`monthly`** → cas clos dans un mois civil révolu.
- **`by_age_days`** (défaut) → cas clos dont `last_updated > egoas_archive_age_days` jours (défaut 60 j).
- **`manual`** → uniquement les cas listés par l'opérateur.

Pour chaque cas éligible :
1. Vérifier `state.yaml.current_phase: done` (sécurité).
2. Selon `egoas_archive_action` :
   - **`auto`** → déplacer direct vers `{project-root}/_egoas/archives/{YYYY-MM}_conversion/{slug}/`
   - **`suggest`** → présenter la liste à l'opérateur
3. Ajouter une ligne dans `archives/index.md`.

### Étape 6 — MàJ des index

Sitia met à jour **`memory/index.md` + `memory/cure-log.md` + `archives/index.md`** :

#### 6a. `memory/index.md` — index sémantique (lu par TOUS les agents)

Format : `tag | fichier#anchor | mots-clés` groupé par fichier curé. Plafond souhaité : **~100 lignes**. Les mots-clés doivent être des **termes de requête naturels**.

#### 6b. `memory/cure-log.md` — état de cure (Sitia + opérateur uniquement)

Suivi chronologique des cures et jobs post-cure. **Pas lu par les autres agents**.

#### 6c. `archives/index.md` — index des archives

Nouvelles entrées pour les cas archivés.

#### 6c-bis. `memory/staleness.md` — tracker `last_cited_at` par anchor curé

Pour chaque ancre listée dans `memory/index.md`, Sitia :
1. Grep le suffixe `#anchor` dans tous les `daily/*.md` postérieurs à la cure précédente.
2. Si ≥ 1 occurrence → `last_cited_at = <date cure>`, `cure_count_since_last_citation = 0`.
3. Si 0 occurrence → `last_cited_at` inchangé, `cure_count_since_last_citation += 1`.

Candidates staleness : `last_cited_at` ≥ 30 jours OU `cure_count_since_last_citation ≥ 4`. Action : **listage informatif uniquement**. Sitia **ne supprime jamais** d'ancre automatiquement.

**Compteur P3** : tracker introduit pour adresser dette de curation prod (audit C:\Ego_SVN cure 05-13 a montré 144 ancres post-cure vs plafond 100 → besoin d'élagage objectivable, déferré tant que `cure_count_since_last_citation ≤ 1`).

#### 6d. `docs/index.md`

⚠️ **non touché par memory-cure**. Maintenu par Pauline via `bmad-index-docs`.

### Étape 6-bis — Append `_journal.md`

Sitia append **une ligne** dans `{egoas_output_folder}/_journal.md` (slug : `YYYY-MM-DD_memory-cure`, complexité : 1 fixe).

### Étape 7 — Rapport final à l'opérateur

Rapport consolidé sauvé dans `{egoas_output_folder}/{slug}/cure-report.md` :

- Scan daily (N daily, X propositions curated)
- Promotion curated (par fichier)
- Rotation archives (policy, cas archivés, taille avant/après)
- Retrieval-misses (détectés cette cure, cumulé toutes cures)
- Candidates staleness (informatif)
- Prochaine cure conseillée

### Étape 8 — state.yaml + daily

MàJ `{egoas_output_folder}/{slug}/state.yaml` (`current_phase: done`, `last_agent: egoas-agent-sitia`).

Append dans `{egoas_memory_folder}/daily/YYYY-MM-DD.md` avec tag `[egoas-memory-cure]`.

## Restitution opérateur

Le rapport de cure suit **`egoas-context.md §R`** : tableaux (promotions par fichier, cas archivés, tags malformés à corriger, conventions opérateur enregistrées), action icône en fin (⚪ INFO ou 🟡 VALIDATION), liens markdown.

## Mode headless

Suivre **§Modes**. Promotions curated auto avec score ≥ 3 ; archivage auto selon `egoas_archive_action: auto` (skip si `suggest`) ; étape 2-bis cross-curated relations **skippée** (mode interactif uniquement).

## Containment workspace

Suivre **§0-ter**. Tout se passe **strictement** dans `{project-root}/_egoas/` (daily/, curated/, egoas-court/, archives/) + `{project-root}/_bmad/config.{toml,user.toml}` en lecture. **Seule exception** : consultation claude-mem via MCP autorisée pour enrichir les propositions.

## Anti-patterns

Cf. **§AP** universels. Spécifiques memory-cure :

- **Promotion d'une entrée qui duplique une existante** → violation. Vérification Grep obligatoire.
- **Devinette du fichier cible d'un tag malformé** → violation. Liste dans rapport, pas de supposition.
- **Skip de la MàJ `memory/index.md`** après une promotion → violation étape 6a.
- **Mélange état de cure et index sémantique** → violation étape 6.
- **Cure close sans append `_journal.md`** → violation.
- **Écriture directe dans `egoas-context.md`** (bundle module) → violation.
- **Archivage d'un cas non terminé** → violation sécurité.
- **Skip de la MàJ `archives/index.md`** après archivage → violation.
- **Rendu de main sans rapport de cure** → violation.
- **Touche à `docs/index.md`** → violation responsabilité (Pauline uniquement).
- **Suppression auto d'une anchor `curated/*.md` candidate staleness** → violation étape 6c-bis.
- **Détection d'un retrieval-miss et omission du rapport** → violation étape 1-bis.
- **Ajout d'un commentaire `<!-- related: -->` sans validation opérateur en mode interactif** → violation étape 2-bis.

## Relationships

- **Déclenché par** : l'opérateur manuellement (typiquement vendredi PM). Sitia rappelle non-bloquant si > 7 jours + vendredi.
- **Dépend de** : toutes les sessions précédentes.
- **Nourrit** : les futures sessions de tous les agents.
