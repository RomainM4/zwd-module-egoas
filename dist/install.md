# Installation egoas v0.0.0

Ce document accompagne le zip de release `egoas-v0.0.0.zip`. Pour installer le module dans ton workspace EGOAS.

## Prérequis

| Élément | Bloquant | Vérification |
|---|---|---|
| Module BMad installé dans le workspace | **Oui** | `/bmad-bmb-setup` doit avoir été exécuté |
| Agents BMad parents (`bmad-agent-{analyst,pm,architect,dev,tech-writer}`) installés | **Oui** | dans `<workspace>/.claude/skills/` |
| Python ≥ 3.11 | **Oui** | `py -3 --version` (Windows) ou `python3 --version` (Linux/macOS). Requis pour `tomllib` stdlib (lecture TOML) |
| Modules Python `tomlkit` + `PyYAML` | **Oui** | `python -m pip install tomlkit PyYAML` — `tomlkit` préserve les commentaires opérateur lors du merge config |
| `git` ou `svn` CLI | Recommandé | workflows VCS-aware ; `svn` requis pour la majorité des workflows EGOAS legacy |
| `pandoc` | Optionnel | bloque uniquement `/egoas-doc-to-md` |
| `gh` CLI | Optionnel | uniquement pour les mainteneurs du module |
| Embarcadero Delphi 10.3 ou compatible | Optionnel | requis pour `/egoas-migrate-v12` et les workflows Amélie qui produisent du code Delphi |

## Étapes — installation initiale (nouveau workspace)

1. **Extraire le zip** :
   ```bash
   unzip egoas-v0.0.0.zip -d /tmp/egoas-extract
   ```

2. **Copier les skills** dans le `.claude/skills/` du workspace cible :
   ```bash
   cp -r /tmp/egoas-extract/skills/egoas-* <workspace>/.claude/skills/
   ```

3. **Redémarrer Claude Code** dans le workspace cible (pour qu'il découvre les nouveaux skills).

4. **Lancer `/egoas-setup`** :
   - Le setup initialise `<workspace>/_egoas/` (memory, docs, scripts, hooks).
   - Pose le `CLAUDE.md` workspace override (anti-leak auto-memory natif Claude Code, validé sur incidents production).
   - Fusionne la config egoas dans `<workspace>/_bmad/custom/config.toml` (team) + `<workspace>/_bmad/custom/config.user.toml` (personal). Les fichiers managed `_bmad/config.toml` / `_bmad/config.user.toml` ne sont pas touchés.
   - Active les hooks runtime via `<workspace>/.claude/settings.json`.

5. **Vérifier** :
   ```
   /egoas-help
   ```
   Doit lister les workflows egoas disponibles.

## Mise à jour d'un workspace déjà installé

Un workspace consommateur installé en version antérieure se met à jour en 3 étapes :

1. **Extraire** le nouveau zip (idem § Installation étape 1).
2. **Re-copier** les skills (les anciens fichiers sont écrasés, les nouveaux sont ajoutés) :
   ```bash
   cp -r /tmp/egoas-extract/skills/egoas-* <workspace>/.claude/skills/
   ```
3. **Re-run `/egoas-setup`** dans une session Claude Code du workspace. Il détecte une install existante et :
   - Propage les mises à jour du bundle (`_egoas/egoas-context.md` notamment).
   - Ajoute les nouvelles ressources livrées (templates, hooks, scripts).
   - **Ne casse pas** la config existante : `_bmad/custom/config.toml` (table `[egoas]`) est mergé in-place, pas écrasé. Les commentaires opérateur sont préservés (via `tomlkit`). Les valeurs opérateur déjà définies sont conservées comme défauts.
   - **Ne touche jamais** `_egoas/memory/` (curated, daily, cure-log) — la mémoire workspace est sacrée.

**À savoir** : le re-setup remplace `<workspace>/_egoas/egoas-context.md` par la version du bundle. Si tu avais édité ce fichier localement (ajout `§X-bis`), tes éditions sont écrasées — vérifie le CHANGELOG de la nouvelle release pour voir si elles ont été promues officiellement (auquel cas no-op) ou si elles doivent être ré-appliquées.

Aucune migration auto des slugs `_egoas/egoas-court/<slug>/` existants n'est livrée. Si un changement de version introduit une nouvelle convention de structure interne, la migration des slugs existants reste manuelle (cf. section « Migration d'un slug existant à plat » du `_egoas/egoas-context.md` post-setup).

## Premiers pas

| Cas | Commande |
|---|---|
| Démarrage orchestré complet (Sitia) | `/egoas-agent-sitia <demande>` |
| Bug à corriger depuis un ticket | `/egoas-fix-bug <url-ticket>` |
| Refactor ciblé | `/egoas-refactor <scope>` |
| Dev d'une feature (workflow rapide) | `/egoas-dev <description>` |
| Migration V11→V12 (spécifique EGOAS) | `/egoas-migrate-v12 <module>` |
| Convertir un .docx/.pdf en markdown | `/egoas-doc-to-md <path>` |
| Reprise de cas en cours | `/egoas-continue <slug>` |
| Cure mémoire (vendredi conseillé) | `/egoas-memory-cure` |
| Code Delphi (Amélie en direct) | `/egoas-agent-technicien-delphi <story>` |

## Configuration

Variables principales (modifiables via `/egoas-setup` ou directement dans `_bmad/custom/config.user.toml` table `[egoas]`) :

| Variable | Défaut | Sens |
|---|---|---|
| `egoas_verbosity` | `beginner` | `beginner` / `advanced` |
| `egoas_context_budget_tokens` | `800000` | Budget tokens de contexte (Opus 1M) |
| `egoas_archive_policy` | `by_age_days` | Stratégie de rotation des archives |
| `egoas_archive_age_days` | `60` | Âge (jours) avant archivage d'un cas clos |
| `egoas_archive_action` | `suggest` | `auto` / `suggest` |

## Désinstallation

```bash
rm -rf <workspace>/.claude/skills/egoas-*
rm -rf <workspace>/_egoas/
```

Retirer manuellement la table `[egoas]` de `<workspace>/_bmad/custom/config.toml` et `<workspace>/_bmad/custom/config.user.toml`, ainsi que les entrées `egoas-*` de `<workspace>/.claude/settings.json`.

## Liens

- Repo source : https://github.com/RomainM4/zwd-module-egoas
- CHANGELOG : voir `CHANGELOG.md` dans le repo
- Architecture mémoire : dérivée du template `zwd-module` (mémoire-optimisée curated/daily/cure-log + pipeline FEATURE-PIPELINE A→B→C)
- Héritage domaine : porté depuis le module legacy `egoas-module` (21 jours d'usage production C:\Ego_SVN validés)
