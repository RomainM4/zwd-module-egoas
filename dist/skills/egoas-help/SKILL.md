---
name: egoas-help
description: 'Liste toutes les fonctionnalités du module egoas. Use when the user runs /egoas-help or asks "aide egoas", "que peut egoas", "list egoas commands".'
---

# egoas Help

Affiche un récapitulatif clair de toutes les fonctionnalités du module egoas.

## Ce que tu fais

1. **Lire** `{project-root}/_bmad/module-help.csv` (format CSV avec header `module,skill,display-name,menu-code,description,action,args,phase,after,before,required,output-location,outputs`).

2. **Filtrer** les lignes dont la première colonne est exactement `egoas`. Si **aucune ligne** ne correspond, informer l'opérateur que le module egoas n'est pas encore installé et lui proposer de lancer `/egoas-setup`.

3. **Lire** `{project-root}/_bmad/custom/config.user.toml` (table `[egoas]`) pour récupérer `egoas_verbosity` (défaut : `beginner` si absent). Adapter le niveau de détail :
   - **beginner** → inclure une section « Comment ça marche ? » qui explique brièvement le concept master + portes directes en 4-5 lignes, puis un tableau détaillé avec exemples.
   - **advanced** → juste le tableau des commandes, sans explication méta.

4. **Afficher** un tableau Markdown propre avec ces colonnes :

   | Menu | Commande | Description |
   |------|----------|-------------|

   Où :
   - `Menu` = `menu-code` (ex: `SE`, `HE`, `DV`, `RF`, `FB`)
   - `Commande` = `/` + `skill` (ex: `/egoas-agent-sitia`, `/egoas-fix-bug`)
   - `Description` = le champ `description`

   Ordonner les lignes ainsi :
   1. `egoas-setup` (installation/reconfig)
   2. `egoas-help` (ce skill — pour référence)
   3. `egoas-agent-sitia` (porte d'entrée principale, orchestrateur)
   4. `egoas-continue` (reprise d'un cas en cours)
   5. Les workflows portes directes par ordre alphabétique :
      - `egoas-dev`
      - `egoas-doc-to-md`
      - `egoas-document`
      - `egoas-fix-bug`
      - `egoas-memory-cure`
      - `egoas-refactor`
      - `egoas-review`

5. **Section « 🪝 Hooks runtime »** — uniquement si `{project-root}/_egoas/hooks/` existe. Tableau compact des hooks productifs détectés (scan `pre-tool-use/`, `stop/`, `session-start/`, hors `lib/` et fichiers `_*.py`) croisé avec `.claude/settings.json` pour distinguer actifs / présents-non-activés. Pointeur 1 ligne vers `_egoas/hooks/README.md` pour le détail.

6. **Ajouter après le tableau** (en mode beginner seulement) :
   - Une section « Quand utiliser quoi ? » qui distingue entrée orchestrée (`/egoas-agent-sitia`) vs portes directes.
   - Une section « Premiers pas » avec 2-3 exemples concrets.
   - Un pointeur vers `/egoas-setup` si l'opérateur veut changer de mode.

## Mode dégradé — module non installé

Si la lecture du CSV ne retourne aucune ligne `egoas`, afficher :

```
⚠️ Le module egoas n'est pas encore installé dans ce projet.

Pour l'installer :

    /egoas-setup

Prérequis pour l'install :
  - Instance BMad configurée (`/bmad-bmb-setup` d'abord si besoin)
  - Agents BMad installés (analyst, pm, architect, dev, tech-writer)

Une fois installé, relance /egoas-help pour la liste des fonctionnalités.
```

## Format attendu de la sortie (mode beginner, exemple)

```markdown
# 🎭 egoas — module Claude Code généraliste

egoas te donne un **assistant agentique** pour tes développements multi-domaines :
dev de feature, refactor, bugfix, composition multi-projets, documentation.

Tu as deux modes d'entrée :

- **`/egoas-agent-sitia`** — point d'entrée orchestré. Le master cote la complexité
  de ta demande (1-5) et appelle les bons agents BMad wrappés. Idéal quand tu ne
  sais pas trop comment attaquer.

- **`/egoas-{porte-directe}`** — entrée nommée. Bypass master, appelle direct le
  workflow configuré. Idéal quand tu sais ce que tu veux.

Toutes les sessions produisent un **plan structuré** avant tout code.

## Commandes disponibles

| Menu | Commande | Description |
|------|----------|-------------|
| SE | `/egoas-setup` | Installe ou reconfigure le module |
| HE | `/egoas-help` | Cette aide |
| MA | `/egoas-agent-sitia` | Orchestration complète, complexity-driven |
| CO | `/egoas-continue` | Reprise d'un cas en cours |
| DV | `/egoas-dev` | Dev nouvelle feature, pipeline complet |
| DM | `/egoas-doc-to-md` | Convertit .docx/.pdf/... → Markdown (pandoc) |
| DC | `/egoas-document` | Produit/MàJ de la documentation |
| FB | `/egoas-fix-bug <url>` | Corrige un bug depuis un ticket |
| MC | `/egoas-memory-cure` | Curation hebdo de la mémoire (vendredi) |
| RF | `/egoas-refactor` | Refactor ciblé, verdict no-regression |
| RV | `/egoas-review` | Revue qualité sur code existant |

## 🪝 Hooks runtime

Scripts Python que Claude Code exécute à des moments précis pour transformer certaines règles en garde-fous synchrones.

| Event | Hook | Type |
|---|---|---|
| PreToolUse/Bash | `vcs-commit-guard` | Bloquant |
| PreToolUse/Write|Edit | `memory-tag-validate` | Warn |
| Stop | `restitution-lint` | Warn |
| SessionStart | `memory-cure-reminder` | Suggestif |

Détail dans `_egoas/hooks/README.md`.

## Quand utiliser quoi ?

- Tu as un **ticket** et c'est clairement un bug : `/egoas-fix-bug <url>`
- Tu veux **refactor** une zone précise : `/egoas-refactor`
- Tu as une **feature à coder** et elle est claire : `/egoas-dev`
- Tu veux **reviewer** un code déjà produit : `/egoas-review`
- Tu ne sais **pas trop** ce que tu veux : `/egoas-agent-sitia`

## Premiers pas

Essaie par exemple :

    /egoas-fix-bug <ticket-url>
    /egoas-doc-to-md "C:\chemin\vers\spec.docx"
    /egoas-agent-sitia "Ajoute une fonctionnalité X au projet Y"

Pour changer le niveau d'explication (beginner ↔ advanced), relance `/egoas-setup`.
```

## Notes de design

- **Statique** : pas d'invocation d'agent, pas de LLM complexe — juste de la lecture de CSV + affichage. Exécutable instantanément.
- **Langue** : l'UI du skill est en français.
