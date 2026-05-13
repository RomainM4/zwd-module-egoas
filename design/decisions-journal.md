# Journal des décisions zwd-module-egoas

Chronologique, append-only. Chaque décision majeure avec date, contexte, alternatives écartées, rationale.

Règle : toute évolution future du module **doit** ajouter une entrée ici (cf. [maintenance-guide.md](maintenance-guide.md)).

---

## 2026-05-13 — Création du repo

- **Code** : `egoas`
- **Nom humain** : zwd-module-egoas — module Claude Code domaine EGOAS sur architecture zwd
- **Origine** : fork architectural de `zwd-module` (v0.3.0) + héritage domaine de `egoas-module`
- **Motivation** : migrer `egoas-module` vers l'architecture mémoire-optimisée `zwd` (memory-cure, curated/daily/cure-log, FEATURE-PIPELINE A→B→C, DEV-MEMORY-LAYOUT) sans perdre l'identité domaine EGOAS (agents Sitia, Technicien Delphi).
- **Choix structurels** :
  - Préfixe skills : `egoas-*` (continuité naming avec egoas-module legacy)
  - Format config BMad : TOML uniquement (pas de YAML legacy)
  - Skills domaine portés directement : `egoas-agent-sitia`, `egoas-agent-technicien-delphi`
  - Skill mainteneur : `zwd-module-builder` (non renommé — invocation `/zwd-module-builder` conservée)
- **Alternative écartée** : repartir de zéro sans réutiliser zwd-module → ré-invention complète du pipeline mémoire optimisé déjà éprouvé.
- **Prochaine étape** : exécuter `/zwd-module-builder` avec le prompt de migration (cf. [../MIGRATION-PROMPT.md](../MIGRATION-PROMPT.md)) pour porter les 17 skills génériques `egoas-*` depuis `egoas-module` vers l'architecture zwd.
