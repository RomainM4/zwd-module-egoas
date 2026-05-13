#!/usr/bin/env bash
# install-builder-locally.sh — Installe zwd-module-builder dans .claude/skills/
# pour usage dans la session de développement du repo zwd-module-egoas.
#
# Le skill zwd-module-builder n'est PAS distribué (exclu du zip de release,
# absent de module-help.csv). Il vit dans dist/skills/ comme source de vérité,
# et doit être copié vers .claude/skills/ pour être triggable par Claude Code
# dans cette session de dev.
#
# .claude/ est gitignored — cette installation locale n'est pas versionnée.
#
# Usage : depuis la racine du repo zwd-module-egoas
#   bash scripts/install-builder-locally.sh
#
# Idempotent : ré-exécution écrase la copie locale.

set -e

SRC="dist/skills/zwd-module-builder"
DEST=".claude/skills/zwd-module-builder"

if [ ! -d "$SRC" ]; then
  echo "ERREUR : source introuvable : $SRC"
  echo "Lance depuis la racine du repo zwd-module-egoas."
  exit 1
fi

mkdir -p "$DEST"
rm -rf "$DEST"/*
cp -r "$SRC"/* "$DEST/"

echo "zwd-module-builder installe : $DEST"
echo "Le skill est invocable via /zwd-module-builder dans la session Claude Code."
echo "Pour configurer le workspace de test : creer .zwd-builder.local.yaml a la racine du repo."
