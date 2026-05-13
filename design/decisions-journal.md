# Journal des décisions zwd-module-egoas

Décisions atomiques chronologiques **append-only**. Ne jamais réécrire une entrée passée. Pour évoluer une décision, ajouter une nouvelle entrée datée qui amende ou supersede l'ancienne (mentionner explicitement la référence).

---

## 2026-05-13 — Construction initiale v0.1.0 (feature `migrate-egoas-to-zwd`)

Migration du module legacy `egoas-module` v2.6.0 vers la nouvelle architecture mémoire-optimisée dérivée de `zwd-module` v0.3.0. Sept décisions cadres validées soft gate Phase A.

### D1 — Runtime path `_egoas/` (pas `_zwd/`)

**Retenu** : `_egoas/` (workspace runtime, alignement préfixe module + rétro-compat).

**Rationale** : 21 jours d'usage production `C:\Ego_SVN` ont accumulé une mémoire workspace stable (`_egoas/memory/curated/` × 4 catégories, 30 décisions, 62 idioms, 23 bugfixes, 12 user-preferences, `cure-log.md` 142 L après 7 cures). Rebrand vers `_zwd/` casserait cette mémoire prod. Conséquence : tous les chemins skills + hooks utilisent `_egoas/memory/...`, `_egoas/egoas-court/`, `_egoas/hooks/`. La structure interne (`curated/decisions.md`, `idioms.md`, `bugfixes.md`, `user-preferences.md`, `index.md`, `cure-log.md`, `daily/`, `staleness.md`, `retrieval-misses.md`) est conservée à l'identique.

### D2 — Fusion `zwd-agent-master` ⊕ `egoas-agent-sitia` → `egoas-agent-sitia` unique

**Retenu** : un seul skill `egoas-agent-sitia` v0.1.0 absorbant l'identité Sitia legacy (281 L, narrative « Je suis Sitia », routage 6 agents) ET l'architecture `zwd-agent-master` (176 L, complexity 1-5, soft-gates, state.yaml, restitution §R, context-budget split 80 %). Pas de skill `egoas-agent-master` distinct dans v0.1.0.

**Rationale** : Sitia est déjà l'orchestratrice EGOAS bypass-only depuis l'initialisation du module legacy. L'ajout d'un master générique séparé en plus aurait créé deux portes d'orchestration concurrentes. L'opérateur a tranché : Sitia conserve son identité métier EGOAS (immuable selon contrainte MIGRATION-PROMPT) et gagne en architecture (complexity-driven, gates, state.yaml détaillé). Plafond livraison : 280 L (livré : 193 L, marge 87 L).

### D3 — `egoas-compose` SKIP v0.1.0 (report v0.2.0 ou skip définitif)

**Retenu** : pas de skill `egoas-compose` dans v0.1.0.

**Rationale** : Audit empirique production : 0 cas multi-projet sur 21 jours. EGOAS est un domaine monolithe Delphi (Ego.exe + EgoWebSrvc.exe partagent `_UnitSource/`). Le compose zwd vise des contextes mosaïques (multi-repos, multi-projets) qui n'existent pas en EGOAS. Réintroduisible v0.2.0 si signal apparaît.

### D4 — `egoas-roadmap` GO MVH

**Retenu** : porter `zwd-roadmap` (153 L) tel quel comme `egoas-roadmap`.

**Rationale** : utile à tout projet pour synchroniser markers HTML dans `_egoas/roadmap.md`. Production prod a montré JOB-* tracking informel dans `cure-log.md` (cures 04-29 → 05-13) qui mérite une formalisation roadmap. Coût d'intégration faible (port direct).

### D5 — `egoas-memory-cure` = base zwd 230 L + 3 injections P3, skip ego-context scoring

**Retenu** : base `zwd-memory-cure` (230 L condensée) + injections P3 validées par compteurs prod :
- **Étape 1-bis** Détection retrieval-misses (Levenshtein ≥ 0.70 OR ≥ 2 keywords). Compteur : 19 misses cumulés cures 04-29 → 05-13 résolus.
- **Étape 2-bis** Cross-curated relations bidirectionnelles (max 5 par anchor). Compteur : 13 relations posées cure 05-13.
- **Étape 6c-bis** Staleness tracker (`last_cited_at` + `cure_count_since_last_citation`, listage informatif uniquement). Compteur : 144 ancres post-cure 05-13 vs plafond 100.

**Skipped v0.1.0** : Étape 5 zwd « propose-ego-context scoring 3-critères 24/30 ». Compteur 0 promotion validée prod v2.5 (propositions 04-29 rejetées). Report v0.2.0 si signal récurrent post-feedback. Plafond livraison : 320 L (livré : 215 L).

### D6 — `egoas-agent-dev` (BMad-wrappé) + `egoas-dev` (workflow) coexistent

**Retenu** : porter les deux.

**Rationale** : modèle zwd respecté — `zwd-agent-dev` est un agent BMad-wrappé invocable par master, `zwd-dev` est un workflow porte directe bypass orchestrateur. EGOAS legacy avait fusionné implicitement les deux (`egoas-dev` workflow porte directe et pas d'agent dev distinct). v0.1.0 clarifie : agent (Skill tool invocation par Sitia) + workflow (commande slash bypass).

### D7 — Scope v0.1.0 = tout MVH en 8 tours ; v0.2.0 = compose + ego-context scoring + raffinements post-feedback

**Retenu** : livrer 20 skills distribués + 1 internal en v0.1.0, pas de split v0.1/v0.1.1.

**Rationale** : la migration livre l'intégralité du périmètre EGOAS d'un coup pour faciliter l'adoption opérateur. v0.2.0 est réservé aux ajouts qui dépendent du feedback usage v0.1.0.

### Cadence commits

- **8 tours** numérotés T1-T8, commits atomiques par tour sur master local (pas de push pendant T1-T7).
- **Soft gate Phase B → C** validé opérateur (« go » + « go commit »).
- **Push + tag v0.1.0** à T8 après validation handoff.

### Validation empirique post-livraison

Recette §7 du `plan.md` (14 critères) intégralement passée avant tag. Voir `design/features/migrate-egoas-to-zwd/handoff.md` pour le détail final.
