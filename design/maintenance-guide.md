# Guide de maintenance zwd-module-egoas

Point d'entrée procédural pour faire évoluer le module `zwd-module-egoas`. Couvre la reprise de contexte, le cycle de maintenance, les règles d'immuabilité, et les procédures types.

## Reprise de contexte mainteneur

Voir [README.md](README.md) §« Reprise de contexte mainteneur ». Les 6 fichiers à lire dans l'ordre.

## Cycle de maintenance type

1. Ouvrir une issue GitHub (ou ticket interne) décrivant l'évolution.
2. Créer une branche `feature/<short-slug>` depuis `master`.
3. Reprise de contexte (cf. README.md).
4. Exécuter `/zwd-module-builder <demande>` qui pilote Phase A (Discovery) → Phase B (Plan) → Phase C (Implémentation).
5. Phase A produit `design/features/<slug>/discovery.md`.
6. Phase B produit `design/features/<slug>/plan.md`.
7. Phase C exécute les tours numérotés et produit `design/features/<slug>/handoff.md` (final, immuable).
8. Mettre à jour `CHANGELOG.md` avec la version SemVer cible dans `[X.Y.Z] - YYYY-MM-DD`.
9. Mettre à jour `design/decisions-journal.md` avec la décision majeure.
10. Mettre à jour `design/roadmap.md` (retirer item livré, ajouter hors-scope reportés).
11. `scripts/validate-module.ps1` (lance grep anti-fuite + checks SKILL-A1 + cohérence version).
12. `scripts/deploy-local.ps1 <workspace-test>` pour test runtime.
13. Commit + push branche.
14. Merge `master`.
15. Tag : `git tag v<X.Y.Z> -m "egoas v<X.Y.Z>"` puis `git push origin v<X.Y.Z>`.
16. `scripts/build-zip.ps1 -Version <X.Y.Z>` produit `releases/egoas-v<X.Y.Z>.zip`.
17. `gh release create v<X.Y.Z> ./releases/egoas-v<X.Y.Z>.zip --title "egoas v<X.Y.Z>" --notes-file <release-notes.md>`.

## Règles d'immuabilité (bump major requis pour modifier)

- Nom des agents (`egoas-agent-master`, `-analyste`, `-pm`, `-architecte`, `-dev`, `-recetteur`, `-archiviste`, `-sitia`, `-technicien-delphi`)
- Structure filesystem `_zwd/` runtime (memory, docs, scripts, archives, cas-court, integrations)
- Format slug `YYYY-MM-DD_descriptor`
- Format `state.yaml`
- 3 index `index.md` (memory, docs, archives)
- Règles d'or `egoas-context.md` §0-bis (livrables) et §0-ter (containment workspace)

## Évolutions minor (X.Y+1.0)

- Ajout capability à un agent existant
- Ajout workflow porte directe
- Enrichissement `egoas-context.md` (sections nouvelles)
- Nouvelle variable config (avec défaut rétro-compatible)
- Nouvelle intégration externe

## Évolutions patch (X.Y.Z+1)

- Bugfix dans un SKILL.md
- Clarification de formulation
- Correction typo
- Amélioration anti-pattern (sémantique préservée)

## Recette grep — leçons cross-features

Pour retrouver toutes les leçons §11 capturées dans les handoffs passés :

```bash
grep -rn "^## §11" design/features/*/handoff.md
grep -rA 50 "Leçons apprises" design/features/*/handoff.md
```

## Pièges à éviter

1. Modifier `dist/` sans mettre à jour `design/decisions-journal.md` → la prochaine maintenance reprend sans contexte.
2. Tester sur le workspace de production au lieu d'un workspace de test → utiliser `deploy-local.ps1`.
3. Versionner `_zwd/` runtime dans ce repo → hors scope (runtime ≠ module).
4. Laisser fuir des infos personnelles dans `dist/skills/` → `validate-module.ps1` avant tout commit.
5. Faire une minor qui est en réalité breaking → en cas de doute, c'est un major.

## Dépendances

- Claude Code (desktop ou VSCode)
- Git + `gh` CLI
- PowerShell (Windows) pour les scripts
- Module BMad installé dans le workspace de test
