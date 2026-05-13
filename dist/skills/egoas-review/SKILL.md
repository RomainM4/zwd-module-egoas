---
name: egoas-review
description: 'Revue qualité sur code **déjà produit** — audit d''une branche, d''une plage de commits, ou d''une liste de fichiers. Le module ne produit pas de code, il juge. egoas-agent-recetteur fait le travail. Porte directe du module egoas. Use when operator runs /egoas-review <scope> or says "audite cette branche", "review ce commit".'
---

# /egoas-review — Audit qualité sur code existant

**Porte directe** du module egoas, **non productive** : ici le code est **déjà produit** (par un humain, par un autre module, par une session passée). `egoas-agent-recetteur` fait l'audit.

**Usage typique** :
- Audit avant merge d'une branche
- Seconde couche de review après un `/egoas-dev` ou `/egoas-fix-bug`
- Revue qualité d'un commit suspect
- Check compliance sur du code récemment livré par un collègue

**Différence avec la Phase C standard** : le pipeline n'est **pas** déclenché (pas de Phase A, pas de Phase B). Entrée directe en **mode review**. Le livrable final est `review-changes.md` (pas de `final.md` obligatoire).

## On Activation

Suivre le **contrat d'activation `egoas-context.md §A` étapes 1-1bis**. Étapes spécifiques :

1. **Parser l'argument `<scope>`** — formats acceptés :
   - **Branche** : `--branch <branch-name>`
   - **Plage de commits** : `--git-range HEAD~10..HEAD` (ou équivalent VCS du projet)
   - **Liste de fichiers** : `--files "path1,path2,..."`
   - **Dossier complet** : `--dir <relative-path>`

   Si aucun flag, demander en interactif. Le scope doit être **dans `{project-root}`** (cf. **§0-ter**).

2. **Estimer la complexité du scope** (1-5) selon taille :
   - 1 : < 3 fichiers ou < 100 lignes de diff
   - 2 : 3-10 fichiers ou 100-500 lignes
   - 3 : 10-30 fichiers ou 500-2000 lignes
   - 4 : 30-100 fichiers ou 2000-5000 lignes
   - 5 : > 100 fichiers ou > 5000 lignes de diff

   En cas de doute, **tirer vers le haut**.

3. **Créer le slug** : `{YYYY-MM-DD}_review-{short-descriptor}` + dossier `{egoas_output_folder}/{slug}/` + `state.yaml` initial.

4. **Recherche historique 4 niveaux** — appliquer **§12** pour détecter des cas similaires déjà reviewés.

## Pipeline

### Étape 1 — Détection PRD éventuel

Chercher dans `{egoas_output_folder}/` et `archives/index.md` un cas récent correspondant au scope. Si trouvé :
- Charger son `PRD.md`, `architecture.md`, `stories/` si disponibles.
- Les utiliser pour la compliance check PRD du recetteur.

Si aucun PRD trouvé : le recetteur travaille sans PRD. Le « PRD compliance check » devient un « code vs commentaires + docstrings » check (la doc du code lui-même).

### Étape 2 — Invocation recetteur

Invoquer `egoas-agent-recetteur` avec :
- Scope résolu (fichiers concrets)
- PRD éventuel (ou absent)
- Instruction : audit adversarial 3 couches + 6 axes compliance + build re-verification (si modif détectée)

Le recetteur produit `reviews/review-changes.md` dans `{egoas_output_folder}/{slug}/`.

### Étape 3 — Build re-verification (conditionnelle)

Si le scope touche du code modifié depuis le dernier build connu, le recetteur **relance le build** du composant cible. Si build rouge → mentionné comme violation bloquante.

Si le scope est purement en lecture/historique (audit d'un commit déjà buildé en prod), la re-vérif peut être **skippée** avec justification explicite dans le verdict.

### Étape 4 — Verdict + production final

Pas d'archiviste (pas de `final.md` obligatoire). Le **livrable final** est le `reviews/review-changes.md` produit par le recetteur, complété par :

- **Score de compliance par axe** (encoding / nommage / i18n / boundary / VCS / build) : vert / orange / rouge
- **Liste des violations** (avec chemin:ligne si applicable)
- **Liste des régressions suspectées** (cas similaires trouvés dans `curated/bugfixes.md` ou archives)
- **Verdict global** : GO / GO avec réserves / NO-GO

Si complexité ≥ 4, le recetteur peut proposer un `retrospective-review-{slug}.md` complémentaire pour formaliser des leçons.

### Étape 5 — state.yaml + daily

À la fin, MàJ `state.yaml` (`current_phase: done`, `current_step: review-done`, `last_agent: egoas-agent-recetteur`).

Appender dans `daily/YYYY-MM-DD.md` avec tag `[egoas-review]` :
1. Scope reviewé
2. Complexité estimée
3. Verdict + nombre de violations par axe
4. Régressions suspectées
5. Éventuelles propositions curated

## Modulation par complexité

| Niv | Action recetteur |
|---|---|
| **1** | `bmad-code-review` **rapide** (Blind Hunter uniquement). Pas de build re-verif sauf modif détectée. |
| **2** | 3 couches `bmad-code-review` + compliance 6 axes. |
| **3** | Idem niv 2 + `bmad-review-edge-case-hunter`. Table PRD compliance si PRD trouvé. |
| **4** | Review **par fichier modifié**. Plusieurs `review-changes-{file}.md` éventuellement. |
| **5** | Idem niv 4 + synthèse globale. `bmad-retrospective` si scope = epic complet archivé. |

## Restitution opérateur (verdict)

Le verdict du recetteur suit **`egoas-context.md §R`** : tableaux (6 axes compliance avec verdict par axe, violations trouvées, demandes de correction), identifiants explicités, action icône en fin (🟢 GO / 🟡 GO avec réserves / 🔴 NO-GO), liens markdown vers `review-changes.md` + livrables amont reviewés.

## Mode headless

Suivre **§Modes**. `/egoas-review <scope> --headless` — le recetteur produit verdict en autonomie. Si NO-GO → liste de corrections, le workflow s'arrête sans escalade.

## Containment workspace

Suivre **§0-ter**. Scope rejeté si chemin absolu hors workspace ; lecture seule sur les sources VCS ; écriture limitée à `{egoas_output_folder}/{slug}/`, `daily/`, `state.yaml`.

## Anti-patterns

Cf. **§AP** universels. Spécifiques review :

- **Production de code** → violation. `/egoas-review` n'est **pas** productif. Audit révèle qu'il faut corriger → NO-GO avec liste de corrections — pas de patch automatique. L'opérateur lance ensuite `/egoas-fix-bug` ou `/egoas-dev` séparément.
- **Scan `archives/` intégral** → violation **§12**. Passer par `index.md`.
- **Skip de la build re-verif sur du code modifié** → violation (sauf justification explicite scope = audit historique).
- **Verdict sans les 6 axes compliance** → violation.

## Relationships

- **Complémentaire** à `/egoas-fix-bug`, `/egoas-refactor`, `/egoas-dev` — peut être lancé **après** pour seconde couche, ou **en standalone** pour auditer du code externe.
- **Pas de lien** avec archiviste dans ce workflow — pas de `final.md` obligatoire.
- **Alimente** `curated/bugfixes.md` et `curated/idioms.md` via les propositions du recetteur.
