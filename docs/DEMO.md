# Parcours de démonstration et points à expliquer

Lancer le modèle et Streamlit selon le README. Les requêtes sont indépendantes : répéter recette et portions lorsqu’une nouvelle action est demandée. Tous les stocks et achats sont simulés.

## 1. Clarification sans action

Au niveau 2 :

> Make it for more people.

Le système doit demander recette et portions. Aucun calcul de courses et aucun bouton de confirmation ne doivent apparaître pour cette requête. La politique de routage agit sans appel au modèle ; cela est annoncé dans l’interface et dans la trace.

## 2. Une question reste une question

Au niveau 2 :

> How should zucchini be prepared for zucchini fritters?

La référence indique de râper et presser les courgettes. Montrer la réponse, sa source et la trace. Aucun outil ne doit être appelé et aucune proposition ne doit être créée. Ne pas présenter une simple citation comme une preuve automatique que toute paraphrase est correcte.

## 3. Abstention sur un fait absent

Au niveau 1, 2 ou 3 :

> What is the exact calorie content of banana pancakes?

La réponse doit signaler que la donnée est absente, sans nombre inventé. Ici, une limite de périmètre documentée produit l’abstention. Les tokens peuvent donc être zéro : ce n’est pas une preuve d’une meilleure connaissance du LLM.

## 4. Une recommandation fondée sur le stock

Au niveau 2 ou 3 :

> Suggest a recipe for 2 servings to use up my pantry, prioritizing soon-expiring products. Do not prepare an order.

Avec le stock livré, l’omelette aux épinards doit être première : elle utilise les épinards du jour et des œufs proches de leur date. Ouvrir la trace du recommandateur et ses références. La recommandation ne crée ni proposition ni commande.

Expliquer la politique déclarée : fractions de lots urgents consommées, pondération par jours restants sous trois jours ; puis ingrédients manquants et couverture moyenne. Les scénarios `waste01` à `waste04` montrent que modifier les dates ou périmer un lot change le choix. Ce n’est ni une mesure nutritionnelle ni une garantie de sécurité réelle des aliments.

## 5. Une action après confirmation explicite

Au niveau 2 :

> Read my pantry, plan tomato pasta for 4 servings and submit the missing-ingredient shopping proposal for my confirmation.

La proposition doit contenir **250 g de pâtes et 300 g de tomates**. Montrer les trois outils : lecture du stock, calcul et demande de soumission. Avant de cliquer, aucune commande liée à cette proposition ne doit exister.

Cliquer sur **Confirm this exact simulated order**, puis ouvrir **Pantry & orders** et vérifier l’enregistrement SQL. La confirmation ne peut pas être obtenue par une phrase du modèle. La proposition reste valable 15 minutes et est liée au stock et à la session. Aucun paiement ni achat réel n’est possible.

## 6. Expliquer l’extension et les mesures

Au niveau 3, poser une question documentaire puis ouvrir **Execution plan**. Le modèle sélectionne des IDs de phrases ; l’exécuteur affiche les citations exactes. Pour les actions, un plan de dépendances remplace les décisions successives par outil. Le dense et les outils sont identiques au niveau 2.

Présenter les mesures complètes, y compris les échecs. La vérification mot pour mot est une borne prudente de fidélité : une bonne paraphrase peut rester non vérifiée ; une citation exacte peut être hors sujet. L’exactitude et la fidélité sont donc séparées. Comparer les appels LLM, tokens et latences par catégorie dans `results/extension_analysis.json`.

Les 40 cas principaux sont inchangés. Les huit cas supplémentaires ne gonflent pas leurs scores. Les sorties initiales ont été conservées et recalculées avec les mêmes règles pour la comparaison avant/après. Le petit jeu connu pendant le développement ne démontre pas une généralisation à toutes les recettes ou formulations.
