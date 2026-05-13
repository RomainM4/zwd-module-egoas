# Guide de maintenance zwd-module-egoas

Procédures opérationnelles pour le mainteneur du module (cycle release, bump version, tests, diagnostic).

## Cycle de release SemVer

### Pre-release checklist

1. **Toutes les features ouvertes mergées** : `design/features/*/handoff.md` présent pour chaque slug actif.
2. **CHANGELOG.md `[Unreleased]` complet** : section décrivant les changements de la version cible.
3. **`scripts/validate-module.ps1`** passe sans erreur (`exit 0`).
4. **`scripts/sync-from-manifest.py --check-only`** passe sans drift (`exit 0`).
5. **Anti-fuite** : `grep` sur `dist/` ne révèle aucun match `Romain|r\.molle|rorororopo` hors whitelist (`RomainM4/zwd-module-egoas|github\.com/RomainM4`).
6. **Skills bannis** : aucun `egoas-agent-master`, aucun `egoas-compose` dans `dist/skills/` (cf. D2, D3).
7. **SKILL-A1 grep** : aucun mot banni dans `dist/skills/*/SKILL.md` (`désormais|à présent|anciennement|ne… plus|ne porte plus|migré vers|déplacé dans|remplacé par|depuis v0\.|historiquement`).

### Bump + tag + release

```powershell
# 1. Bump (manifest → derived files + CHANGELOG + egoas-context Historique)
.\scripts\bump-version.ps1 -NewVersion 0.2.0

# 2. Revue diffs
git diff

# 3. Re-validate
.\scripts\validate-module.ps1

# 4. Commit release
git add -A
git commit -m "release v0.2.0"

# 5. Tag
git tag -a v0.2.0 -m "egoas v0.2.0"
git push origin master v0.2.0

# 6. Build zip
.\scripts\build-zip.ps1

# 7. GitHub release
gh release create v0.2.0 .\releases\egoas-v0.2.0.zip --title "egoas v0.2.0" --notes-file CHANGELOG.md
```

## Évolution du module (nouvelle feature)

1. Ouvrir `/zwd-module-builder` dans une session Claude Code sur ce repo.
2. Phase 0 Discovery obligatoire (audit `dist/skills/`, `_egoas/memory/` test workspace, conventions, CHANGELOG, features passées).
3. Phase A `design/features/<slug>/discovery.md` ≤ 80 L + soft gate.
4. Phase B `design/features/<slug>/plan.md` ≤ 200 L + soft gate scope MVH.
5. Phase C tours numérotés + handoff final 12 sections HANDOFF-FORMAT.
6. Validate + bump + tag + release.

## Diagnostic d'un workspace cassé

Symptômes courants après `/egoas-setup` :

| Symptôme | Cause probable | Fix |
|---|---|---|
| Hook `memory-tag-validate.py` non actif | `merge-hooks-settings.py` a échoué silencieusement | Re-run `/egoas-setup` + vérifier `<workspace>/.claude/settings.json` contient les 4 hooks `_egoas/hooks/...` |
| Auto-memory natif Claude Code écrit dans `~/.claude/projects/...` | `CLAUDE.md` workspace override absent ou non lu | Vérifier `<workspace>/CLAUDE.md` contient §1-§7. Recopier depuis `dist/skills/egoas-setup/assets/CLAUDE.md` si absent |
| `[propose-curated]` malformés dans `daily/` | Hook PreToolUse non actif | Idem hook diagnostic |
| `claude-mem priming` tronque `Read` sur `egoas-context.md` ou `SKILL.md` | Hook claude-mem actif | Contournement Bash `cat <file>` documenté |

## Tests de smoke

Sur un workspace de test (`C:\Ego_SVN` ou tmp clone) :

1. `/egoas-setup` → vérifier création `_egoas/` complète (memory, docs, scripts, hooks)
2. `/egoas-help` → vérifier liste 12 workflows + 8 agents
3. `/egoas-agent-sitia <demande simple>` → vérifier Phase A intake + slug `YYYY-MM-DD_*` créé
4. `/egoas-memory-cure` → vérifier scan daily + cure-report sans erreur
5. `/egoas-continue <slug>` → vérifier reprise via `state.yaml`

## Procédure rollback

Si un release v0.X.Y casse un workspace consommateur :

1. `git tag -d v0.X.Y` (local) + `git push origin :refs/tags/v0.X.Y` (remote)
2. `gh release delete v0.X.Y --cleanup-tag`
3. Documenter dans `CHANGELOG.md` section `[Rollbacks]` + nouvelle entrée `decisions-journal.md`
4. Reprendre la feature en cause via `/zwd-module-builder` Phase A
