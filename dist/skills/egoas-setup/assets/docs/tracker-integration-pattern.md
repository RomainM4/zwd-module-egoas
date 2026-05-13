---
title: 'Pattern d''intégration tracker — lecture ticket + posting commentaire'
audience: '/egoas-fix-bug et tout futur workflow lié à un système de tickets'
last_updated: '2026-04-30'
---

# Pattern d'intégration tracker

Workflow réutilisable pour lire un ticket d'un système de tracking externe et poster un commentaire de clôture. Système configuré dans `_egoas/integrations.yaml > tracker`.

## Lecture d'un ticket

### Préconditions

1. **Lire `{project-root}/_egoas/integrations.yaml`** — récupérer `tracker.base_url`, `tracker.url_template`, `tracker.access_mode`, `tracker.type`. Si `tracker.enabled: false` ou `base_url: ''` → refus avec message :

   ```
   ❌ Aucun système de tickets n'est configuré dans _egoas/integrations.yaml.
      Relance /egoas-setup pour renseigner ton tracker (Redmine / Jira / GitHub Issues / autre).
   ```

2. **Parser l'argument** :

   - URL complète — validée : doit **commencer par `tracker.base_url`** lu dans `integrations.yaml`. Toute URL externe est rejetée.
   - Identifiant seul (ex: `#12345` ou `12345`) — l'URL complète est construite au runtime via `tracker.url_template` avec substitution `{id}`.
   - Si argument absent → demande interactive à l'opérateur.

### Lecture selon `access_mode`

| Mode | Méthode | Notes |
|---|---|---|
| **`playwright`** (défaut) | `mcp__playwright__browser_navigate` + `browser_snapshot` + `browser_evaluate` selon besoin | L'opérateur **doit être connecté** dans son navigateur — sinon page de login → remonter erreur claire (« connecte-toi au tracker dans le navigateur et relance »). Toute lecture est tracée par le tracker comme une lecture humaine. |
| **`api`** | `GET {base_url}{api-path}` avec token lu dans `integrations.user.yaml` | Si token absent/vide → refus + pointer vers `/egoas-setup`. |
| **`agentic`** | Via MCP dédié configuré dans `integrations.yaml` | Trace user agentic clairement isolée côté tracker. |

### Données à extraire

- Identifiant + type de ticket (selon `tracker.type`)
- Titre + description
- Branche / version cible (si l'info est présente dans le ticket)
- Composant cible
- Pièces jointes éventuelles (copier dans `{egoas_output_folder}/{slug}/workfiles/attachments/` si présentes)

## Posting d'un commentaire de clôture

### Préparation du draft

Format imposé du commentaire (template par défaut, override via `tracker.comment_template`) :

```
#{ticket} - {description courte}

{résumé technique 1-2 lignes}.
{Vérifications effectuées : recette, build, etc.}

Détails : voir {project-root}/_egoas/egoas-court/{slug}/final.md
```

Enregistré dans `{egoas_output_folder}/{slug}/ticket-comment.md`.

### Posting selon `access_mode`

| Mode | Méthode | Confirmation opérateur |
|---|---|---|
| **`playwright`** (défaut) | `mcp__playwright__browser_navigate` vers le ticket + `browser_fill_form` sur le champ commentaire + `browser_click` submit | **Confirmation opérateur explicite obligatoire** en mode interactif. En **mode headless → ne poste jamais**, laisse le fichier en draft pour copie manuelle. |
| **`api`** | `POST {base_url}{api-path}` avec le token | **Confirmation opérateur obligatoire** en interactif. |
| **`agentic`** | Via MCP dédié, identité user agentic clairement tracée côté tracker | Cf. politique production future. |

**Dans tous les cas**, le draft `ticket-comment.md` reste disponible pour copie-colle manuelle par l'opérateur (fallback).

## Anti-patterns

- **URL/token tracker hardcodé** dans un livrable de session → violation **§13**. Toujours passer par `integrations.yaml`.
- **Posting ticket sans confirmation opérateur** (mode interactif) → violation. Jamais automatique.
- **Posting ticket en mode headless** → interdit. Le draft reste en fichier, copie manuelle.
- **Sortie de `{project-root}` hors lecture/écriture tracker via Playwright MCP ou API** → violation containment **§0-ter**.
