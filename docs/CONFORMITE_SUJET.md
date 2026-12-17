# Correspondance avec le sujet

Cette grille indique où examiner les exigences. La conformité d’un composant ne signifie pas que le modèle réussit tous les cas : les échecs restent dans les résultats.

| Exigence | Implémentation ou preuve |
|---|---|
| Quatre niveaux accessibles | `app.py`, sélecteur 0–3 ; `eval.py --levels` |
| Niveau 0 sans documents ni outils | `chef/engine.py`, branches du niveau 0 |
| Découpage justifié | 37 chunks entiers, 30 recettes + 7 règles ; README et rapport |
| Embeddings denses réels | `chef/retrieval.py`, FastEmbed BGE-small 384 dimensions, normalisation et cosinus |
| Pas de troncature du corpus | Audit du tokenizer BGE : maximum 75 tokens, limite du modèle 512 |
| Citations | IDs validés ; N3 affiche les petits chunks sélectionnés avec leur source ; pertinence mesurée séparément |
| Abstention | Périmètre explicite et prompt ancré ; 5 cas dédiés ; texte évalué sans rejeter un ratio documenté ; limites déclarées |
| Au moins trois outils décrits en JSON (quatre présents) | `chef/tools.py`, constante `SCHEMAS` |
| Au moins un outil qui agit | `submit_order`, écriture dans SQLite |
| Classification des effets | Champ `effect` des schémas + tableau README |
| Confirmation explicite | `Tools.approve`, inaccessible au dispatcher ; bouton dédié dans `app.py` |
| Validation des règles métier par code | Decimal, unités, portions, dates, session, proposition immuable et idempotence |
| Boucle bornée et remontée des erreurs | `chef/engine.py`, limites d’étapes et tokens ; sorties d’erreurs renvoyées au modèle |
| Composant sans framework | Boucle d’agent, dispatch/validation, calculateur, BM25, RRF et évaluation en Python |
| Au moins 40 cas | `tests.jsonl` inchangé : 20 / 5 / 10 / 5 ; 8 cas supplémentaires séparés, dont 4 stocks anti-gaspillage |
| Recherche : Recall@5 et MRR | `eval.py`, IDs attendus indépendants des résultats |
| Exactitude et fidélité | Rubriques de relations/négations ; contrôle exact + audit NLI indépendant ; calibration 20 références IA, validation 20 autres ; revue humaine en attente |
| Succès sur état final | Oracles indépendants ; lecture du SQL et comparaison exacte des quantités |
| pass^3 | Trois graines pour chacune des 10 tâches ; les trois doivent réussir |
| Tokens et latence | Usage du serveur et horloge monotone ; prompts répétés comptabilisés |
| Une extension | DAG adaptatif, vagues de lectures et réparation bornée ; `chef/workflow.py` ; même recherche dense |
| Mesure de l’extension contre le niveau 2 | Challenge frais, mêmes capacités et validateurs, 6 scénarios × 3 graines × 2 niveaux ; contrôles SQL ; absence de gain conservée si observée |
| Choix d’extension motivé par les échecs | Traces initiales qa19/qa11 : contradiction avec la source et action non demandée. Routage corrigé en commun ; plan de preuves/actions mesuré contre le niveau 2 ; voir docs/REVISION.md. |
| Traces JSONL | `results/benchmark/raw.jsonl` ; traces et confirmations de l’interface dans `results/live/` |
| Une commande d’évaluation | `python eval.py`, serveur et dépendances installés ; README pour reprendre ou conserver les résultats livrés |
| README, requirements, exemple d’environnement | `README.md`, `requirements.txt`, `.env.example` |
| Rapport PDF, 4 pages maximum | `deliverables/Rapport_Anti_Waste_Chef.pdf`, vérification du nombre de pages dans le générateur |
| Cinq échecs analysés | Traces réelles sélectionnées dans le rapport ; `deliverables/failure_selection.json` |
| Vidéo de 3 à 5 minutes | MP4 v1.1 historique fourni ; montage v1.2 avec voix des auteurs encore à faire, parcours `docs/DEMO_V1_2_VOIX.md` |
| Reproductibilité et confidentialité | Manifeste, versions, hash du modèle ; archive sans clés, `.env`, modèles ou dépendances |

Le sujet mentionne une remise au 30 novembre 2026 ; la réalisation a lieu après cette date. La date effective et l’acceptation d’une remise tardive restent à vérifier auprès de l’enseignant.
