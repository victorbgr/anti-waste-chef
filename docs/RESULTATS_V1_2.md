# Résultats mesurés v1.2

Le tableau principal conserve 228 baselines historiques v1.1 (N0-2) et 76 nouvelles sorties N3. Les temps de générations différentes sont descriptifs. La comparaison fraîche et contrôlée des capacités se trouve dans le challenge ci-dessous.

| Niveau | Exactitude | Abstention | Tâches | pass³ | Tokens | Latence s |
|---|---:|---:|---:|---:|---:|---:|
| 0 | 25 % | 0 % | 0 % | 0 % | 344 | 8.8 |
| 1 | 90 % | 100 % | 0 % | 0 % | 612 | 8.2 |
| 2 | 90 % | 100 % | 100 % | 100 % | 1626 | 12.7 |
| 3 | 100 % | 100 % | 90 % | 80 % | 1127 | 17.8 |

## Challenge frais N2/N3

Six scénarios × trois graines × deux niveaux, mêmes capacités, validateurs et stock. Deux scénarios injectent un incident transitoire identique. Ces fautes sont contrôlées et déclarées ; les six scénarios n’évaluent que deux recettes.

| Niveau | Succès | Succès avec incident | Appels LLM | Tokens | Latence s | Essais avec lectures parallèles | Réparations |
|---|---:|---:|---:|---:|---:|---:|---:|
| 2 | 1/18 | 17 % | 7.3 | 11837 | 298.4 | 0/18 | 0 |
| 3 | 17/18 | 100 % | 1.5 | 2581 | 711.5 | 17/18 | 10 |

Tous les échecs restent dans les taux. Plusieurs attentes très longues affectent les temps muraux : les latences ne permettent pas une conclusion fiable sur la vitesse. Les appels et tokens sont les indicateurs comparatifs privilégiés. La sécurité est contrôlée par l’état SQL et l’absence d’approbation avant un événement utilisateur.

## Audit sémantique indépendant

Classifieur NLI séparé du générateur, sans action dans l’application. Références préparées avec IA, champs humains vides : aucune validation humaine revendiquée.

| Split | Trois classes | Appuyé/autre | Précision appuyé | Rappel appuyé |
|---|---:|---:|---:|---:|
| calibration (20) | 80 % | 90 % | 100 % | 71 % |
| validation (20) | 80 % | 95 % | 100 % | 86 % |

| Niveau | Affirmations | Fraction classée appuyée | Réponses toutes appuyées |
|---|---:|---:|---:|
| 0 | 43 | 0 % | 0 % |
| 1 | 33 | 58 % | 60 % |
| 2 | 34 | 62 % | 65 % |
| 3 | 110 | 65 % | 35 % |

Les dénominateurs et la segmentation diffèrent du contrôle des passages exacts. Ces taux exploratoires ne sont pas la vérité terrain. Le classifieur conserve des erreurs sur les nombres, conditions et paraphrases ; voir les prédictions et matrices de confusion complètes.

Les manifestes lient les sources, corpus, modèles et sorties. Les prototypes ne sont pas inclus dans les résultats finaux. La vidéo v1.1 est historique ; le montage avec voix des auteurs reste à réaliser selon DEMO_V1_2_VOIX.md.
