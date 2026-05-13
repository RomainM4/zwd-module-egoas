---
name: egoas-doc-to-md
description: 'Convertit un document bureautique (.docx, .pdf, .pptx, .xlsx, .odt, .html, .rtf, .epub) en Markdown via pandoc. Structure le résultat dans _egoas/docs/. Porte directe du module egoas. Use when operator runs /egoas-doc-to-md <path> or says "convertis ce doc en markdown".'
---

# /egoas-doc-to-md — Conversion document → Markdown

**Porte directe utilitaire** du module egoas. Convertit un fichier bureautique en Markdown via `pandoc`, fait **nettoyer et structurer** le résultat par l'archiviste, puis le place dans `{project-root}/_egoas/docs/` pour qu'il soit accessible à tous les agents egoas.

**Complexité typique** : 1 (Trivial). Pas d'analyste, pas de pm, pas d'architecte, pas de dev, pas de recetteur. Juste pandoc + archiviste (+ éventuelle review finale).

## On Activation

Suivre le **contrat d'activation `egoas-context.md §A` étapes 1-1bis**. Étapes 2-4 non applicables (workflow utilitaire sans cas amont). Étapes spécifiques :

1. **Vérifier la présence de `pandoc`** : `pandoc --version`. Si absent → message d'erreur clair pointant vers `/egoas-setup` (pandoc déclaré dépendance optionnelle) et **arrêt**.
2. **Parser l'argument** : chemin vers le fichier source (relatif au workspace ou absolu **dans `{project-root}`** — jamais hors workspace).
3. **Valider le fichier source** : existence + extension supportée (`.docx`, `.pdf`, `.pptx`, `.xlsx`, `.odt`, `.html`, `.rtf`, `.epub`). Si non supportée → message clair + arrêt.

## Pipeline

### Étape 1 — Conversion pandoc (brute)

Exécuter `pandoc` pour produire un Markdown brut :

```bash
pandoc <source> -o {egoas_output_folder}/{YYYY-MM-DD_slug}/workfiles/converted-raw.md --from <auto> --to markdown --extract-media={egoas_output_folder}/{YYYY-MM-DD_slug}/workfiles/media/
```

- `--extract-media` : les images sont extraites dans un sous-dossier `media/`.
- Format source détecté automatiquement par pandoc via l'extension.
- Si pandoc produit des warnings, les conserver dans le log mais continuer.

### Étape 2 — Structuration par archiviste

Invoquer `egoas-agent-archiviste` avec :
- `converted-raw.md` en input
- Instruction : *« Nettoie et structure ce markdown issu de conversion pandoc. Corrige les artefacts typiques (tableaux cassés, listes incorrectes, titres mal hiérarchisés), préserve le contenu. Produis `converted.md` final. »*

L'archiviste utilise `bmad-write-document` ou simplement une passe de restructuration markdown sur `converted-raw.md` → `converted.md`.

### Étape 3 — Validation markdown

**Optionnel** (niv 1 skip, ou sur demande explicite) : invoquer `egoas-agent-recetteur` avec `bmad-validate-doc` + éventuellement `bmad-editorial-review-prose`.

### Étape 4 — Placement final

Déplacer `converted.md` depuis `workfiles/` vers `{project-root}/_egoas/docs/` avec un nom lisible :

```
{project-root}/_egoas/docs/{nom-source-sans-extension}.md
```

Si un fichier du même nom existe déjà :
- **Mode interactif** : demander à l'opérateur (écraser / renommer / annuler).
- **Mode headless** : suffixer avec timestamp `{nom}-{YYYYMMDDHHMM}.md`, logger le warning.

Les médias extraits sont déplacés vers `{project-root}/_egoas/docs/media/{nom-source}/` si présents.

### Étape 5 — Production du `final.md` du cas

L'archiviste produit un `final.md` court :

```markdown
# Final — {slug}

**Date** : YYYY-MM-DD
**Type** : Conversion document → Markdown

## Source
- Chemin : <path source>
- Format : <docx|pdf|...>

## Résultat
- Markdown produit : `{project-root}/_egoas/docs/<nom>.md`
- Médias extraits : <count> fichiers dans `_egoas/docs/media/<nom>/` (si applicable)

## Recette
- pandoc : ✅ / ❌ (warnings : <n>)
- Restructuration : ✅ / ❌

## Liens
- `workfiles/converted-raw.md`
- `workfiles/converted.md`
- `_egoas/docs/<nom>.md`
```

## state.yaml

À la fin, écrire le `state.yaml` du cas (`current_phase: done`, `last_agent: egoas-agent-archiviste`).

## Daily entry

Appender dans `{egoas_memory_folder}/daily/YYYY-MM-DD.md` avec tag `[egoas-doc-to-md]` :

1. Fichier source converti
2. Markdown produit dans `_egoas/docs/`
3. Taille source vs taille markdown (ordre de grandeur)
4. Nb médias extraits

## Mode headless

Suivre **§Modes**. `/egoas-doc-to-md <path> --headless` exécute sans confirmation et gère les conflits de nom dans `_egoas/docs/` par suffixage timestamp (jamais d'écrasement silencieux).

## Dépendances externes

- **pandoc** : bloquant. Warning dans `/egoas-setup` si absent. `/egoas-doc-to-md` refuse de démarrer si `pandoc --version` échoue.

## Containment workspace

Suivre **§0-ter**. Source **dans `{project-root}`** uniquement (si l'opérateur veut convertir un fichier externe, copier d'abord manuellement) ; destination toujours dans `{project-root}/_egoas/docs/`.

## Anti-patterns

Cf. **§AP** universels. Spécifiques doc-to-md :

- **Écrasement silencieux** d'un fichier existant dans `_egoas/docs/` → jamais sans confirmation (interactif) ou suffixage (headless).
- **Pandoc warnings ignorés** → consignés dans `final.md` section Recette.

## Relationships

- **Complémentaire** à `/egoas-document` (production de doc originale).
- **Peut être suivi** d'un `/egoas-agent-sitia` si l'opérateur veut ensuite exploiter la doc convertie dans un cas orchestré.
