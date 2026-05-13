---
title: 'Intégrations externes — 3 modes d''accès supportés (playwright / api / agentic)'
audience: 'Workflows fix-bug, document, et tout futur workflow tracker (Redmine/Jira/GitHub/...)'
last_updated: '2026-04-30'
---

# Intégrations externes — 3 modes d'accès supportés

**Aucun endpoint, URL, identifiant externe ou credential n'est jamais hardcodé** dans un SKILL.md, un brief d'agent, ou un livrable de session (`daily/`, `curated/`, `egoas-court/*`). Tout passe par :

- **`{project-root}/_egoas/integrations.yaml`** — structure et config non-secrets
- **`{project-root}/_egoas/integrations.user.yaml`** — secrets (tokens, credentials), **gitignore obligatoire**

## Trois modes d'accès supportés

| Mode | Canal | Usage typique | Credentials côté module ? |
|---|---|---|---|
| **`playwright`** (défaut) | Playwright MCP pilote le navigateur déjà connecté par l'opérateur | Majorité des cas : l'opérateur est authentifié dans son navigateur, le module pilote pour naviguer/extraire | **Non** — la session d'auth est celle du navigateur, gérée par l'opérateur |
| **`api`** | Appel HTTP direct avec token API | Scénarios headless ou d'automatisation où le navigateur n'est pas disponible | **Oui** — token dans `integrations.user.yaml` |
| **`agentic`** | MCP dédié exposant une vue restreinte via un user agentic avec droits limités | Mode production : traçabilité, conformité, séparation des responsabilités | **Oui** — credentials user agentic (créés par l'admin) dans `integrations.user.yaml` |

## Mode `playwright` — considérations sécurité

**Hors scope du module egoas** :

- Le module utilise la session navigateur déjà ouverte par l'opérateur. Les **droits effectifs** sont ceux du compte humain connecté — ni plus, ni moins.
- La sécurité de cette session (MFA, déconnexion auto, verrouillage machine, séparation des sessions pro/perso) est **la responsabilité de l'opérateur et de son admin IT**, pas du module.
- Si un agent effectue une action via Playwright MCP, c'est **comme si l'opérateur l'avait faite lui-même** — les logs externes ne distinguent pas une action humaine d'une action pilotée par un agent.

**Conséquence pour les agents egoas** : toute action d'écriture externe via Playwright (ex: poster un commentaire ticket) est **précédée d'une confirmation opérateur explicite** en mode interactif, sauf si l'opérateur a explicitement opté pour un mode `--headless` qui accepte ce risque.

## Règle opérationnelle

Un agent qui constate une URL/token hardcodée dans un livrable de session doit la **remplacer immédiatement** par une lecture `integrations.yaml` et signaler l'incident dans `daily/` avec tag `[<agent>][propose-egoas-context]` pour audit à la cure suivante.

**Exception unique** : `/egoas-setup` peut mentionner une URL d'exemple dans ses messages à l'opérateur (`"ex: https://tracker.exemple.fr"`) — ce sont des indications d'entrée, pas des hardcodes de config.
