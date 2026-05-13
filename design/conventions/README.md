# conventions/ — règles de projet stables

Ce dossier contient les **règles transverses** du module zwd. Chaque convention vit dans son propre fichier, avec un frontmatter `status: 'active'` et un champ `applies_to`.

## Index

| Convention | Rôle | Statut |
|---|---|---|
| [SKILL-A1.md](SKILL-A1.md) | État pas évolution — interdit l'accumulation de phrases historiques dans les SKILL.md | active |
| [HANDOFF-FORMAT.md](HANDOFF-FORMAT.md) | Squelette obligatoire des `features/<slug>/handoff.md` | active |
| [FEATURE-PIPELINE.md](FEATURE-PIPELINE.md) | Formalise le pipeline A→B→C (discovery / plan / handoff) appliqué par `zwd-module-builder` | active |
| [DEV-MEMORY-LAYOUT.md](DEV-MEMORY-LAYOUT.md) | Meta-convention sur le dossier `design/` lui-même | active |

## Contrat du dossier

Une convention :
- Est **transverse** (s'applique à plusieurs skills / fichiers ou à la mémoire dev)
- A un **statut** explicite (`active`, `deprecated`)
- A un champ `applies_to` listant la portée
- Évolue par **bump major** si rupture sémantique, sinon par patch

Un fichier qui ne remplit pas ces 3 critères ne va pas dans `conventions/`. Il va dans :
- `decisions-journal.md` si c'est une décision atomique
- `maintenance-guide.md` si c'est une procédure
- `features/<slug>/handoff.md` si c'est une décision liée à une feature précise
