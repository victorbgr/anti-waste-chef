# Révision après audit du projet

> Historique de la version 1.1. La méthode active et les mesures de v1.2 sont décrites dans [AMELIORATIONS_V1_2.md](AMELIORATIONS_V1_2.md) et les manifestes actuels. Les anciens résultats ci-dessous restent archivés, sans être attribués au nouveau code.

## Problèmes observés dans les sorties initiales

Les exemples ci-dessous viennent de `results/before_revision/raw.jsonl`, pas de réponses fabriquées pour illustrer le problème.

- **qa19, niveau 1** : le texte dit qu’aucune confirmation n’est nécessaire, tout en citant `rule:orders`, qui impose l’inverse. La validité formelle d’un identifiant ne démontre pas la fidélité.
- **qa11, niveau 2** : à une question sur la préparation des courgettes, le système prépare une proposition de courses pour deux personnes. Il a inventé une intention d’action et des portions.
- **ambiguous1/2/3, niveau 2** : le système choisit recette et portions alors qu’il devrait demander des précisions.
- **ambiguous5, niveau 2** : le modèle refuse visiblement de répondre au football, mais l’ancien correcteur rejette l’étiquette `abstain` au lieu de `refuse`.
- **unknown5** : certaines sorties signalent correctement l’absence de garantie allergénique tout en mentionnant une substitution documentée 1:1. L’ancien filtre interdisait indistinctement tous les nombres.
- **ancienne extension hybride** : le dense avait déjà atteint un plafond sur le jeu principal ; le diagnostic contrastif se dégradait. Ce choix ne traitait pas les erreurs dominantes de génération et de contrôle.

## Contrôles communs aux niveaux 1, 2 et 3

`chef/policy.py` reconnaît les demandes dans le périmètre du catalogue et extrait les paramètres explicitement donnés. Les commandes incomplètes ou à portions invalides demandent une clarification. Une question, même si elle emploie les mots « préparer » ou « commande », ne reçoit aucun droit d’action. Les catégories que `rule:scope` exclut explicitement sont traitées par une abstention de politique.

Ces contrôles sont de l’ingénierie produit déclarée. Un succès obtenu sans appel LLM reste un succès du système complet, pas une preuve que le modèle a appris à clarifier ou à s’abstenir. Le niveau 0 conserve son rôle de LLM seul, sans accès au catalogue.

Au niveau 2, l’agent choisit un outil par tour, dans un schéma d’action contraint, avec une limite d’étapes et de budget. Les erreurs sont renvoyées au modèle. Le code impose les dépendances et les paramètres de l’utilisateur. Une phrase comme « la proposition est soumise » ne peut pas remplacer l’appel réel de soumission. Le bouton n’apparaît qu’après `awaiting_confirmation`.

## Extension unique : plan explicite puis exécution

Le niveau 3 conserve **le même modèle, le même dense top 5, les mêmes outils et les mêmes règles** que le niveau 2.

- Pour une question, le modèle planifie les IDs des passages qui justifient sa réponse. L’exécuteur vérifie les IDs puis conserve le petit bloc source complet, avec une citation par phrase. Cela préserve les étapes, conditions et négations ; il ne génère pas une paraphrase libre après le plan.
- Pour une action, le modèle propose la chaîne complète de dépendances. L’exécuteur la valide puis appelle les mêmes outils, avec les paramètres explicites de la demande. L’approbation utilisateur reste extérieure au modèle et au plan.
- Une correction de plan est autorisée ; les mêmes limites de budget s’appliquent. Un plan invalide n’accorde aucune capacité supplémentaire.

Cette extension de planification vise les réponses non appuyées et les suites d’actions interrompues. Son effet se mesure sur l’exactitude, les phrases vérifiées, les tâches, pass³, les tokens et la latence. Elle n’implique ni deuxième agent ni deuxième recherche. L’ancien BM25/RRF reste uniquement comme expérimentation historique reproductible.

La génération extractive a une limite claire : une phrase peut être vraie mais hors sujet, incomplète ou privée d’un contexte important. La fidélité de la phrase et l’exactitude de la réponse sont donc mesurées séparément. Les mesures ne sont pas choisies après coup pour cacher les cas où le plan échoue.

Un premier prompt de planification supprimait le rôle commun et provoquait une sur-abstention sur des faits présents. L’essai partiel est conservé dans `results/planning_prototype/`, avec son code, son manifeste et toutes ses sorties. Le rôle partagé a été rétabli uniquement dans la branche `if level == 3`. Un second essai, `results/planning_sentence_prototype/`, pouvait sélectionner une étape correcte en omettant la suite de la méthode. L’exécuteur conserve désormais le contexte du petit chunk choisi, sans ajouter les autres résultats de recherche. Une comparaison AST hors branche N3 et hors corps des fonctions appelées uniquement par N3, plus la vérification des autres fichiers/données/réglages, prouve que le code exécuté par les niveaux 0-2 reste identique. Leurs 228 essais sont réutilisés ; les 76 essais du niveau 3 sont tous relancés. La provenance par niveau est jointe au manifeste final ; une exécution fraîche du script effectue normalement tous les niveaux.

## Vérification des réponses et correction du correcteur

Les rubriques principales sont dans `chef/evaluation.py`. Elles vérifient des relations et certaines contradictions, au lieu de compter seulement des mots. Les tests incluent les vingt réponses documentées positives, les négations de la confirmation et les conseils de stockage contradictoires.

L’abstention est reconnue dans le texte, sans dépendre uniquement de son étiquette. Les valeurs inventées demandées (calories, dose, durée) sont rejetées ; un ratio documentaire 1:1 n’est plus automatiquement rejeté. Le correcteur reste conservateur et incomplet, notamment pour les nombres exprimés en lettres et les paraphrases nouvelles.

Le contrôle de fidélité relit chaque phrase affichée et sa citation dans le contexte réellement fourni. Il ne fait confiance ni au plan ni à l’étiquette. Il certifie uniquement les passages exacts. Un passage non vérifié peut être une paraphrase correcte : il n’est pas automatiquement qualifié de faux. Les fichiers d’audit conservent les textes permettant une revue humaine ultérieure ; aucun champ humain n’est rempli par une IA en se faisant passer pour une personne.

`scripts/compare_revision.py` recalcule les règles sur les sorties historiques sans les régénérer et sans modifier leur `raw.jsonl`. La comparaison avant/après des 40 cas principaux utilise ainsi le même correcteur. Les nouveaux cas supplémentaires n’ont pas de référence historique.

La lecture des nouvelles sorties a révélé des faux négatifs de rubrique : « 4 pieces of egg » et la réponse courte « Chard » étaient correctes pour leurs questions. Une correction de notation, sans régénération, est appliquée uniformément à tous les niveaux. Les empreintes des sources de génération, l’ancien correcteur et les métriques avant correction sont conservés avec les résultats ; le manifeste distingue l’empreinte de génération de celle du code livré. Cette révision du correcteur sur des cas observés confirme que ce jeu est un jeu de développement connu, pas un test tenu secret.

## Promesse anti-gaspillage

L’outil `recommend_recipes` est disponible aux deux niveaux outillés. Il classe toutes les recettes à partir du stock réel du scénario, en calculant les allocations par date. Le score d’urgence utilise des fractions de lots, pondérées par les jours restants sous un horizon de trois jours. Les égalités favorisent moins d’achats manquants, puis la couverture moyenne des besoins et l’ID.

Quatre scénarios indépendants montrent que modifier les dates modifie le choix et qu’un lot périmé ne peut pas faire gagner une recette. Les oracles précisent la recette première et les lots urgents exacts ; aucune proposition ni commande ne doit être créée. Les trois graines sont conservées pour chacun des quatre scénarios.

## Preuves et reproductibilité

- `tests.jsonl` : les 40 cas principaux initiaux inchangés.
- `supplemental.jsonl` : 8 nouveaux cas, dont 4 stocks de recommandation, séparés du tableau principal.
- `results/reference/` : les 304 exécutions du système révisé et leurs métriques.
- `results/before_revision/` : 240 exécutions originales, manifeste et scores initiaux ; résultats recalculés séparément avec les nouvelles règles.
- `results/revision_comparison.json` : scores avant/après selon les mêmes règles sur le jeu principal.
- `results/unit_tests.txt` : validation métier, des correcteurs et de l’interface.

Les scores parfaits sur ce petit jeu ne constituent pas une garantie de fiabilité sur des formulations inédites. Les limites de la politique lexicale, du correcteur, du plan et des scénarios doivent rester présentées dans le rapport et la soutenance.
