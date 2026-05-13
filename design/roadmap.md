# Roadmap zwd-module-egoas

Forward-looking. Un item ici est une intention, pas un engagement. Découpage en 4 buckets de priorité.

Cycle : un item passe de **parking-lot** → **later** → **next** → **now** quand sa priorité monte ou que ses dépendances se débloquent. À la livraison, l'item est retiré et apparaît dans `decisions-journal.md` + `CHANGELOG.md`.

## Now (en cours, release courante)

| ID | Item | Lié à |
|---|---|---|
| M1 | Migration egoas-module → zwd-module-egoas (port des 17 skills génériques + ajout architecture mémoire zwd) | feature `migrate-egoas-to-zwd` (cf. `MIGRATION-PROMPT.md` racine) |

## Next (release suivante, pré-cadré)

| ID | Item | Type | Rationale |
|---|---|---|---|
| E1 | Workflow `/egoas-migrate-v12` v2 (port depuis egoas-module + adaptation au pipeline zwd) | feature | Skill legacy egoas spécifique au domaine — à conserver |

## Later (concept à explorer)

| ID | Item | Type | Pré-condition |
|---|---|---|---|
| E2 | Hooks runtime egoas-spécifiques (au-delà des 4 hooks zwd standards) | feature | Premier round migration livré |

## Parking-lot (idée brute, non cadrée)

| ID | Item | Source |
|---|---|---|
| — | — | — |

## Légende des types

- **feature** : nouveau workflow / agent / capability
- **bugfix-pluggable** : adaptation d'un composant à un nouveau contexte
- **tooling** : amélioration des outils de dev du module (scripts, validators, builders)
- **research** : exploration sans commit d'implémentation
- **refactor** : réorganisation interne sans changement de contrat
