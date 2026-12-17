# Planification adaptative et fidélité sémantique

## Fonctionnement

Le niveau 3 produit un graphe JSON : identifiants de nœuds, opérations, arguments et dépendances. L'exécuteur valide les cycles, les références aux résultats et les capacités autorisées par la demande. Les lectures indépendantes s'exécutent par vagues, avec deux workers maximum. Les propositions et écritures restent des barrières séquentielles. Une erreur observée peut déclencher au plus deux réparations ; les résultats déjà obtenus sont conservés. Limites : huit nœuds par plan, douze actions au total, budget de 60 000 tokens. Une grammaire JSON et des exemples de format aident le petit modèle ; le code ne choisit pas son graphe.

Un échec réel du prototype a révélé que le modèle répétait des étapes déjà réussies dans son plan réparé. L'exécuteur accepte maintenant ces répétitions uniquement si opération, arguments résolus et dépendances sont identiques ; il réutilise leur résultat sans réexécuter la lecture ou recréer une proposition. Modifier une étape achevée reste interdit. Le prototype partiel et sa trace sont conservés dans `results/adaptive_core_prototype/`, hors des taux finaux.

Pour comparer des recettes, les deux niveaux disposent des mêmes capacités : lecture du stock, inspection des besoins, comparaison et, uniquement sur demande, préparation d'une proposition puis demande de confirmation. Le niveau 2 utilise une boucle ReAct séquentielle. Le niveau 3 peut inspecter les candidats dans une même vague et réutiliser les résultats après un incident. Les quantités et le classement restent calculés par le code. L'approbation appartient exclusivement au contrôle utilisateur dédié.

Deux objectifs peuvent effectivement changer le choix : l'urgence des lots favorise l'omelette aux épinards ; le minimum de lignes manquantes favorise le riz aux épinards. Pour deux portions, les manquants de référence sont un œuf et 50 g d'épinards pour l'omelette, ou 100 g d'épinards pour le riz. Ces valeurs sont fixées avant les mesures : recettes de 4 œufs/150 g et 160 g de riz/200 g d'épinards ; stock de 3 œufs, 100 g d'épinards et 500 g de riz.

## Protocole de comparaison

`evaluation/planning_cases.jsonl` fixe six scénarios : deux critères, lecture seule ou proposition, avec ou sans incident temporaire déclaré. L'incident est injecté une seule fois à l'inspection du riz, de façon identique aux deux niveaux. Il s'agit d'une intervention contrôlée, pas d'un échec naturel du système. Trois graines donnent 36 nouvelles exécutions. L'oracle vérifie le gagnant, les quantités, la proposition et la table SQL vide avant confirmation. Les traces conservent aussi les échecs, les appels LLM, les tokens, les vagues et réparations. Ce petit jeu exploratoire porte sur deux recettes ; il ne démontre pas une généralisation à tous les menus.

Le tableau principal conserve explicitement 228 sorties N0–N2 de la version 1.1. Elles ne sont pas présentées comme régénérées avec le nouveau code. Les 76 sorties N3 sont nouvelles ; le manifeste indique chaque provenance. Les latences historiques et actuelles ne constituent pas une comparaison contrôlée. Le nouveau challenge mesure les deux niveaux avec les mêmes outils et conditions.

## Vérificateur indépendant

Le contrôle des passages exacts est conservé. Un second audit, hors de la génération, utilise [cross-encoder/nli-deberta-v3-small](https://huggingface.co/cross-encoder/nli-deberta-v3-small), un classifieur NLI entraîné sur SNLI/MNLI, exécuté localement en ONNX quantifié. Il n'est ni le modèle générateur Qwen, ni un juge LLM, ni un annotateur humain. Ses poids et son tokenizer sont épinglés par révision et SHA-256 dans `semantic_model.json`. Sa licence est Apache 2.0.

Pour chaque affirmation, l'audit conserve le texte brut, le texte normalisé, ses propres sources citées et les probabilités des classes appuyée, contredite et absente. Les champs sérialisés sont normalisés sans changer quantité, unité, portion ou négation : `For 2 servings: 200 g pasta; …` devient une affirmation par ingrédient, et seul le préfixe `Method:` est supprimé. Les identifiants techniques ne constituent pas des faits culinaires. Les sources inconnues ou absentes échouent sans passer au modèle. Un contexte dépassant 512 tokens reste non vérifié, sans troncature silencieuse.

Les 40 références explicites sont préparées avec assistance d'IA : 20 pour calibrer le seuil et 20 disjointes pour validation. Le seuil est choisi uniquement sur la calibration, avant examen des résultats de validation. Les fichiers conservent les exemples négatifs, paraphrases, quantités et négations modifiées. Les champs humains restent vides dans `evaluation/human_review.csv`. Ne pas appeler ces labels une validation humaine.

Pour une revue indépendante, ouvrir le CSV et masquer d'abord `expected` et `rationale`, puis lire chaque source et affirmation. Remplir `human_label` avec `supported` si toute l'affirmation découle de la source, `contradicted` si elle la contredit, ou `unsupported` si elle ajoute un fait absent. Noter les désaccords et ambiguïtés dans `human_notes`. Ne pas modifier les exemples de validation pour améliorer leur score. Le script préserve les champs humains lors d'une réexécution ; les résultats actuels restent fondés sur les références IA tant qu'une nouvelle version explicitement revue n'est pas publiée.

Mesures exploratoires : exactitude à trois classes 16/20 sur chaque split ; distinction appuyé/non-appuyé 18/20 en calibration et 19/20 en validation. Sur la validation, six des sept affirmations appuyées sont reconnues, et aucune des treize autres n'est déclarée appuyée. Ce petit échantillon ne prouve pas une précision parfaite en production. Les confusions et les erreurs sont publiées dans `results/semantic/calibration.json`. L'audit des réponses réelles peut lui-même se tromper, notamment sur les nombres et conditions : son taux est un indicateur supplémentaire, pas une vérité terrain.

## Reproduction

Avec les dépendances principales et le serveur local actifs :

```powershell
python eval.py
python scripts/eval_planning.py --output results/planning_benchmark
python -m pip install -r requirements-semantic.txt
python scripts/setup_semantic_judge.py
python scripts/calibrate_semantic_judge.py
python scripts/audit_semantic.py --input results/benchmark/raw.jsonl --output results/semantic/new_audit.json
```

Les commandes refusent de mélanger des générations différentes dans un même dossier. Pour reprendre une mesure interrompue sans modification des sources, utiliser `--resume`. La grille humaine peut ensuite être annotée indépendamment ; modifier ses labels impose de publier une nouvelle calibration, sans écraser les résultats historiques.

La vidéo avec narration de la version 1.1 reste une démonstration historique. Le parcours complémentaire dans `DEMO_V1_2_VOIX.md` prépare l'enregistrement avec les vraies voix des auteurs ; la vidéo finale devra être remontée à cette étape.
