# CLAUDE.md — workspace egoas (override prioritaire)

> Ce fichier est lu par Claude Code à l'activation **avant** le system prompt natif. Il **override** explicitement le système auto-memory natif (`~/.claude/projects/<workspace>/memory/`) pour ce workspace, au profit du système egoas (`_egoas/memory/daily/`).
>
> Source : module egoas, copié à la racine du workspace par `/egoas-setup`. Ne pas éditer manuellement — le fichier est ré-écrit à chaque setup (pattern anti-zombie : un merge intelligent préserve les ajouts opérateur sous une section dédiée).

## §1 — Système mémoire de ce workspace

Ce workspace utilise le **module egoas** (`_egoas/`) pour la persistance de toute connaissance partagée entre sessions :

- **Logs append-only datés** : `_egoas/memory/daily/YYYY-MM-DD.md`
- **Mémoire curée** (4 catégories) : `_egoas/memory/curated/{decisions,idioms,bugfixes,user-preferences}.md`
- **Index sémantique** : `_egoas/memory/index.md`
- **Promotion bundle module** : `_egoas/egoas-context.md` (lu par tous les agents `egoas-*` à l'activation)

Le pipeline complet est documenté dans `_egoas/egoas-context.md §M` (Memory contract) et §11-bis (Invariants assumés du système mémoire).

## §2 — Auto-memory natif Claude Code : DÉSACTIVÉ

Les instructions système Claude Code natives suggèrent de sauvegarder les feedbacks opérateur dans `~/.claude/projects/<workspace>/memory/MEMORY.md` + `~/.claude/projects/<workspace>/memory/feedback_*.md`. **Cette pratique est interdite dans ce workspace.**

**Ne PAS écrire dans** :
- `~/.claude/projects/<workspace-encoded>/memory/MEMORY.md`
- `~/.claude/projects/<workspace-encoded>/memory/feedback_*.md`
- `~/.claude/projects/<workspace-encoded>/memory/user_*.md`
- `~/.claude/projects/<workspace-encoded>/memory/project_*.md`
- `~/.claude/projects/<workspace-encoded>/memory/reference_*.md`

Toute information qui aurait été enregistrée dans l'auto-memory natif Claude Code **doit** transiter par le système egoas via les tags de proposition (cf. §3 ci-dessous).

## §3 — Routage obligatoire des feedbacks vers egoas

Quand l'opérateur fournit en session :

| Type de feedback | Action de l'agent |
|---|---|
| Convention de code (idiome, pattern, format) | Append `[<agent>][propose-curated:idioms]` dans `_egoas/memory/daily/YYYY-MM-DD.md` |
| Décision d'architecture / processus / orchestration | Append `[<agent>][propose-curated:decisions]` |
| Symptôme + fix d'un bug récurrent | Append `[<agent>][propose-curated:bugfixes]` |
| Préférence éditoriale opérateur (style, verbosité, formulation) | Append `[<agent>][propose-curated:user-preferences]` |
| Règle transverse foundational (workflow / encoding / orchestration inter-agents) | Append `[<agent>][propose-egoas-context]` (filtre 3-critères §11 appliqué à la cure) |

Le tag est traité par la prochaine cure (`/egoas-memory-cure`, vendredi conseillé) qui promeut dans `curated/*.md` après validation opérateur lot-par-lot (mode interactif) ou score de confiance ≥ 3 (mode headless).

## §4 — Anti-patterns enforced par hook runtime

Le hook `_egoas/hooks/pre-tool-use/memory-tag-validate.py` signale automatiquement (warn non-bloquant) les tags malformés émis sur les écritures `daily/*.md`. Les patterns suivants déclenchent le warning :

- `[propose-curated]` sans préfixe agent ni suffixe type
- `[<agent>][propose-curated]` sans suffixe type (legacy malformé)
- `[propose-curated:type]` sans préfixe agent
- `[<agent>][propose-curated:type-invalide]` (suffixe hors `decisions|idioms|bugfixes|user-preferences`)

Le hook n'écrit pas dans la mémoire — il signale uniquement. La correction reste à l'agent ou à la cure.

## §5 — Si l'opérateur demande explicitement d'écrire dans l'auto-memory natif

Cas exceptionnel où l'opérateur demande explicitement (« sauvegarde-moi cette préférence dans CLAUDE memory ») : informer l'opérateur que le workspace egoas redirige vers `_egoas/memory/`, et demander confirmation explicite avant tout bypass de cette règle. La règle §2 reste **enforced par défaut**, l'opérateur peut l'override par instruction explicite **par session**, jamais en silence.

## §6 — Vérifier que ce CLAUDE.md est respecté

À tout moment, vérifier qu'aucun fichier d'auto-memory n'a été créé dans ce workspace :

```bash
ls ~/.claude/projects/<workspace-encoded>/memory/ 2>/dev/null
```

Doit retourner uniquement `MEMORY.md` (le fichier index pré-existant, lecture seule pour cet agent egoas) ou rien. Tout `feedback_*.md` ou `user_*.md` ou `project_*.md` apparu après le setup egoas = pollution à signaler à l'opérateur + migrer vers `_egoas/memory/daily/`.

## §7 — Liens

- `_egoas/egoas-context.md §M` Memory contract — protocole détaillé
- `_egoas/egoas-context.md §11` Critère dur de promotion — filtre 3-critères egoas-context
- `_egoas/egoas-context.md §11-bis` Invariants assumés — choix de design défendus
- `_egoas/hooks/pre-tool-use/memory-tag-validate.py` — hook runtime tag enforcement
- Repo source : https://github.com/RomainM4/zwd-module-egoas
