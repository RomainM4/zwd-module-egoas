# egoas hooks runtime

Garde-fous synchrones que Claude Code exécute à des moments précis pour transformer certaines règles déclaratives de `egoas-context.md` en signaux runtime.

| Event | Hook | Type | Règles couvertes |
|---|---|---|---|
| PreToolUse/Bash | [svn-commit-guard.py](pre-tool-use/svn-commit-guard.py) | Bloquant | VCS commit interdit (commit reste à la main de l'opérateur — cf. `egoas-context.md §5`) |
| PreToolUse/Write\|Edit | [memory-tag-validate.py](pre-tool-use/memory-tag-validate.py) | Warn | Tags `[agent][propose-curated:*]` / `[propose-egoas-context]` malformés dans `daily/*.md` |
| Stop | [restitution-lint.py](stop/restitution-lint.py) | Warn | §R.1 / §R.3 / §R.4 / §AP restitution opérateur |
| SessionStart | [memory-cure-reminder.py](session-start/memory-cure-reminder.py) | Suggestif (stdout) | Memory hygiene — dette `[propose-curated:*]` |

Ces hooks sont déployés par `/egoas-setup` (script `merge-hooks-settings.py` → fusion dans `.claude/settings.json` du workspace).

## Activer / désactiver un hook

Éditer `.claude/settings.json` du workspace, commenter ou retirer l'entrée correspondant au hook. Pas besoin de relancer Claude Code, le changement est pris en compte au prochain event.

Pour réactiver tous les hooks d'un coup, relancer `/egoas-setup` (le merge ré-injecte le bloc canonique en préservant les autres clés).

## Diagnostiquer un hook

Les commandes hooks dans `.claude/settings.json` utilisent `$CLAUDE_PROJECT_DIR` (variable injectée par Claude Code = project root) pour résoudre les chemins indépendamment du `cwd` au moment de l'invocation. Pour tester manuellement hors Claude Code, remplacer `$CLAUDE_PROJECT_DIR` par le path absolu du workspace :

```bash
# Bash MSYS / Linux / macOS — depuis le workspace root
echo '{"tool_name":"Bash","tool_input":{"command":"git push origin master"}}' \
  | py -3 "$PWD/_egoas/hooks/pre-tool-use/svn-commit-guard.py"
echo $?   # 0 ou 1 selon configuration vcs.driver
```

Sur Windows natif (PowerShell) — depuis le workspace root :

```powershell
'{"tool_name":"Bash","tool_input":{"command":"git push origin master"}}' `
  | py -3 "$PWD\_egoas\hooks\pre-tool-use\svn-commit-guard.py"
$LASTEXITCODE
```

`py -3` est le launcher détecté par défaut sur Windows. Sur Linux/macOS, remplacer par `python3`.

## Codes de sortie

| Exit | Sens |
|---|---|
| 0 | Action autorisée, pas de remontée |
| 1 | Action bloquée, le tool ne s'exécute pas (stderr visible opérateur) |
| 2 | Avertissement non-bloquant, l'action continue (stderr visible opérateur) |

Tout hook qui plante (exception non-prévue) retombe sur exit 0 silencieux — un hook cassé ne bloque jamais Claude Code (fail-open, cf. helper `lib/egoas_hook_common.py`).

## Architecture

| Fichier | Rôle |
|---|---|
| [lib/egoas_hook_common.py](lib/egoas_hook_common.py) | Helpers partagés (UTF-8, `is_inside`, `block` / `warn` / `ok`, `safe_run`) |
| [settings.template.json](settings.template.json) | Bloc canonique fusionné dans `.claude/settings.json` au setup |

## Faux positifs / cas limites

- **`svn-commit-guard`** : la regex matche aussi dans les commentaires Bash (ex: `echo "about git commit"` est bloqué). Trade-off accepté — l'agent peut citer la commande dans un livrable Edit/Write, pas en `Bash echo`. Le driver VCS actif est lu depuis `_egoas/integrations.yaml > vcs.driver` (défaut : `git`).
- **`restitution-lint`** : skip automatique si réponse < 80 caractères ou réponse purement question. Throttling 2 tours pour éviter la répétition d'un même lint après que l'agent l'ait corrigé.
- **`memory-cure-reminder`** : silencieux si dernière cure < 2 jours OU aucun marker `[propose-curated:*]` dans `daily/`. Source de vérité = `_egoas/memory/cure-log.md` (parsé en regex `^## YYYY-MM-DD`).
