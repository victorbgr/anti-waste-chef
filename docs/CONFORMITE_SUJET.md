# Correspondance avec le sujet

Cette grille indique où examiner les exigences. La conformité d’un composant ne signifie pas que le modèle réussit tous les cas : les échecs restent dans les résultats.

| Exigence | Implémentation ou preuve |
|---|---|
| Quatre niveaux accessibles | `app.py`, sélecteur 0–3 ; `eval.py --levels` |
| Niveau 0 sans documents ni outils | `chef/engine.py`, branches du niveau 0 |
| Découpage justifié | 37 chunks entiers, 30 recettes + 7 règles ; README et rapport |
| Embeddings denses réels | `chef/retrieval.py`, FastEmbed BGE-small 384 dimensions, normalisation et cosinus |
| Pas de troncature du corpus | Audit du tokenizer BGE : maximum 75 tokens, limite du modèle 512 |
| Citations | Sources sélectionnées par le modèle dans un schéma contraint, IDs validés et rendus par l’application |
| Abstention | Prompt ancré ; 5 cas dédiés ; règle textuelle explicite, limites documentées |
| Trois outils décrits en JSON | `chef/tools.py`, constante `SCHEMAS` |
| Au moins un outil qui agit | `submit_order`, écriture dans SQLite |
| Classification des effets | Champ `effect` des schémas + tableau README |
| Confirmation explicite | `Tools.approve`, inaccessible au dispatcher ; bouton dédié dans `app.py` |
| Validation des règles métier par code | Decimal, unités, portions, dates, session, proposition immuable et idempotence |
| Boucle bornée et remontée des erreurs | `chef/engine.py`, limites d’étapes et tokens ; sorties d’erreurs renvoyées au modèle |
| Composant sans framework | Boucle d’agent, dispatch/validation, calculateur, BM25, RRF et évaluation en Python |
| Au moins 40 cas | `tests.jsonl` : répartition 20 / 5 / 10 / 5 |
| Recherche : Recall@5 et MRR | `eval.py`, IDs attendus indépendants des résultats |
| Exactitude et fidélité | Rubriques numériques/lexicales et fidélité proxy, limitations explicites ; aucun score humain inventé |
| Succès sur état final | Oracles indépendants ; lecture du SQL et comparaison exacte des quantités |
| pass^3 | Trois graines pour chacune des 10 tâches ; les trois doivent réussir |
| Tokens et latence | Usage du serveur et horloge monotone ; prompts répétés comptabilisés |
| Une extension | Dense + BM25 et fusion RRF uniquement au niveau 3 |
| Mesure de l’extension contre le niveau 2 | Même modèle, corpus, cas, outils et règles ; absence de gain conservée si observée |
| Choix d’extension motivé par les échecs | Diagnostic contrastif séparé : `egg_sandwich` est classé deuxième par le dense. L’hybride est évalué comme candidat pour les identifiants exacts, mais ne corrige pas ce défaut et dégrade le MRR de 0,95 à 0,85. Résultat négatif conservé, sans prétendre améliorer le système. |
| Traces JSONL | `results/benchmark/raw.jsonl` ; traces et confirmations de l’interface dans `results/live/` |
| Une commande d’évaluation | `python eval.py`, serveur et dépendances installés ; README pour reprendre ou conserver les résultats livrés |
| README, requirements, exemple d’environnement | `README.md`, `requirements.txt`, `.env.example` |
| Rapport PDF, 4 pages maximum | `deliverables/Rapport_Anti_Waste_Chef.pdf`, vérification du nombre de pages dans le générateur |
| Cinq échecs analysés | Traces réelles sélectionnées dans le rapport ; `deliverables/failure_selection.json` |
| Vidéo de 3 à 5 minutes | `deliverables/Demonstration_Anti_Waste_Chef.mp4`, captures réelles et narration synthétique clairement annoncée |
| Reproductibilité et confidentialité | Manifeste, versions, hash du modèle ; archive sans clés, `.env`, modèles ou dépendances |

Le sujet mentionne une remise au 30 novembre 2026 ; la réalisation a lieu après cette date. La date effective et l’acceptation d’une remise tardive restent à vérifier auprès de l’enseignant.
