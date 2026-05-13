# foundation/ — construction initiale du module

Ce dossier contient les artefacts de la **construction unique** du module zwd. Il est **gelé** : aucune édition après la livraison de la fondation (v0.1.0).

## Contenu attendu

- `initial-plan.md` — plan d'idéation v0.1.0 (rédigé en Tour 1)
- `tour-N-XXX/` — un dossier par tour de construction initiale, avec les snapshots intermédiaires si pertinents

## Pourquoi gelé

La fondation représente l'état initial du module. Toute évolution post-fondation vit dans `features/<slug>/`, pas ici. Geler `foundation/` :
- Préserve la trace historique de la construction
- Évite la confusion entre archéologie et travail en cours
- Permet à un futur mainteneur de retrouver « comment c'était au début »

## Si tu veux modifier un fichier ici

Stop. Tu ne devrais pas. Demande-toi :
1. Est-ce une **correction d'erreur factuelle** ? → OK, commit avec message explicite « fix(foundation): … ».
2. Est-ce une **mise à jour** parce que les choses ont changé ? → NON. Crée une feature dans `features/` qui documente la mise à jour, et laisse `foundation/` tranquille.
