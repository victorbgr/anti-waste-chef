# Contenu du projet et de ses annexes

## Livrables

- `deliverables/Rapport_Anti_Waste_Chef.pdf` : rapport actualisé, quatre pages, architecture, protocole, résultats, cinq échecs et limites.
- `deliverables/Demonstration_Anti_Waste_Chef.mp4` : vidéo actuelle, environ 4 min 34, avec narration synthétique.
- `deliverables/Demonstration_Anti_Waste_Chef.srt` et `Script_demonstration.txt` : sous-titres et texte de la vidéo.
- `docs/DEMO_V1_2_VOIX.md` : parcours pour le montage actualisé et l'enregistrement avec les voix de Baptiste et Victor.
- `docs/sujet/` : énoncé et première proposition Seitz/Bougro fournis à l'origine.

La vidéo actuelle démontre la version 1.1 ; elle précède le graphe adaptatif décrit dans le rapport v1.2. Le montage actualisé avec les vraies voix reste à réaliser avant une remise qui prétend démontrer cette nouvelle extension.

## Code et reproduction

`README.md` explique l'installation, le lancement et l'évaluation. `app.py`, `chef/`, `data/`, `tests/`, `tests.jsonl`, `supplemental.jsonl` et `scripts/` contiennent le code, les recettes, le stock, les tests et les outils de reproduction. Les fichiers requirements et `.env.example` sont fournis.

Les poids des modèles, l'environnement Python installé, les caches et les clés personnelles ne sont pas inclus dans le ZIP de rendu. Les scripts récupèrent les modèles depuis les sources officielles ; les manifestes et licences sont inclus. Aucun accès au dépôt GitHub privé n'est nécessaire pour lire le code et les livrables contenus dans cette archive.

## Résultats et annexes

- `results/reference/` : 304 sorties, avec provenance des baselines historiques et des nouvelles sorties N3.
- `results/adaptive_challenge/` : 36 essais comparatifs frais, capacités identiques et incidents explicitement déclarés.
- `results/semantic/` et `evaluation/` : audit indépendant, 20 références de calibration et 20 de validation, grille de revue humaine.
- `results/unit_tests.txt` : 81 tests locaux réussis.
- `docs/AMELIORATIONS_V1_2.md`, `RESULTATS_V1_2.md`, `CONFORMITE_SUJET.md` : méthode, résultats et correspondance avec le sujet.
- `docs/THIRD_PARTY_NOTICES.md`, `docs/licenses/` : licences et attributions.
- Les archives de prototypes sont conservées pour expliquer les échecs ; elles sont exclues des taux finaux.

Les références sémantiques ont été préparées avec assistance d'IA : les champs de validation humaine restent à remplir. Les latences du challenge comportent de très longues attentes et ne permettent pas une conclusion fiable sur la vitesse. Les erreurs et limites sont signalées, sans score humain inventé ni garantie de réussite universelle.
