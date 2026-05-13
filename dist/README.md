# zwd-module-egoas — release zip

Version : 0.0.0

Ce zip contient les **skills déployables** du module egoas. Voir [install.md](install.md) pour la procédure complète d'installation.

## Contenu

```
egoas-v0.0.0.zip
├── install.md          Guide d'installation
├── README.md           Ce fichier
└── skills/             skills egoas-* à copier dans <workspace>/.claude/skills/
    ├── egoas-setup/
    ├── egoas-help/
    ├── egoas-agent-sitia/                  Sitia, orchestratrice complexity-driven 1-5
    ├── egoas-agent-technicien-delphi/      Amélie, technicienne Delphi V11/V12
    ├── egoas-agent-{analyste,pm,architecte,dev,recetteur,archiviste}/
    ├── egoas-{dev,refactor,fix-bug,review,document,doc-to-md}/
    ├── egoas-{memory-cure,continue,roadmap}/
    └── egoas-migrate-v12/                  Migration ciblée V11→V12 (spécifique EGOAS)
```

Le skill `zwd-module-builder` (interne au repo de dev du module) **n'est pas inclus** dans ce zip — il vit uniquement dans le repo source.

## Installation rapide (nouveau workspace)

1. Extraire le zip
2. Copier `skills/egoas-*` dans `<workspace>/.claude/skills/`
3. Redémarrer Claude Code
4. Lancer `/egoas-setup`

## Mise à jour d'un workspace déjà installé

1. Extraire le nouveau zip
2. Re-copier `skills/egoas-*` dans `<workspace>/.claude/skills/` (les anciens fichiers sont écrasés)
3. Redémarrer Claude Code
4. Re-run `/egoas-setup` — détecte l'install existante et propage les mises à jour bundle (notamment `_egoas/egoas-context.md`). La config existante n'est pas cassée. La mémoire workspace (`_egoas/memory/`) n'est jamais écrasée.

Détails dans [install.md](install.md).
