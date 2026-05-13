# Roadmap zwd-module-egoas

Forward-looking horizon planning. **Mutable continu** — éditer librement quand le contexte change.

## Now (v0.1.0 livrée)

État au tag `v0.1.0` (2026-05-13) :

- 20 skills distribués : 6 agents BMad-wrappés (Marie, Jean, Victor, dev, Clara, Pauline) + 2 agents domaine (Sitia refondue, Amélie) + 12 workflows portes directes (setup, help, continue, dev, doc-to-md, document, fix-bug, memory-cure, migrate-v12, refactor, review, roadmap)
- 1 skill internal (`zwd-module-builder`) — non distribué
- 4 hooks runtime (svn-commit-guard, memory-tag-validate, memory-cure-reminder, restitution-lint)
- 6 scripts (build-zip, bump-version, deploy-local, sync-from-manifest, validate-module, install-builder-locally)
- 14 assets bundle setup (docs templates × 7, CLAUDE.md override, egoas-context.md, hooks/, scripts merge)
- Manifest SsoT `module-manifest.yaml` + leak_check
- Conventions DEV-MEMORY-LAYOUT v2 (SKILL-A1, HANDOFF-FORMAT, FEATURE-PIPELINE)

## Next (v0.2.0 — features post-feedback prod v0.1.0)

Items reportés par décisions cadres Phase A (cf. `design/decisions-journal.md` 2026-05-13) :

| Item | Origine | Critère de déclenchement |
|---|---|---|
| `egoas-compose` (multi-projet) | D3 SKIP v0.1.0 | Apparition signal cas multi-projet prod ≥ 2 occurrences |
| Ego-context promotion scoring 3-critères (étape 5 memory-cure) | D5 report v0.2.0 | Propositions `[propose-egoas-context]` récurrentes ≥ 3 cures consécutives |
| Refonte profonde workflows portes (tailoring EGOAS) | R2 plan MVH | Feedback opérateur signale skill « trop générique » |
| Hooks EGOAS-spécifiques au-delà des 4 zwd standards | Plan OUT v0.1.0 | Incident prod justifie un compteur P3 |

## Later (horizon v0.x non daté)

- Migration data mémoire prod `C:\Ego_SVN\_egoas\memory\` vers structure v0.2+ si évolution du layout curated (jamais en patch, toujours en minor)
- Outillage observabilité : dashboard agrégeant cure-logs + retrieval-misses + staleness sur un workspace
- Intégration tracker alternative à Redmine (Linear ? GitHub Issues ?) si demande opérateur

## Parking lot (idées non triées)

- Pattern matching cross-curated avancé (au-delà Levenshtein) — embedding sémantique
- Mode `--audit-only` pour cure (zero-write, dump diff)
- Auto-clean `archives/` au-delà d'un seuil dur
- Helper `/egoas-doctor` pour diagnostiquer un workspace cassé (hooks absents, config dérivée, etc.)

## Hors scope (refus explicites)

- E2E framework (DUnit, Playwright, Cypress) — refusé R-K5 par Jean + Clara, validation par diff byte-identique + bench chiffré + recette manuelle documentée. Réévaluable si EGOAS migre vers une stack avec infra QA intégrée native.
- Auto-commit / auto-push depuis agents — toujours opérateur-in-the-loop (D Containment workspace §0-ter).
- Bypass auto-memory natif Claude Code en silence — toujours via CLAUDE.md workspace override explicite (D `egoas-setup` §2).
