# Correspondance avec le sujet

Cette grille indique où examiner les exigences. La conformité d’un composant ne signifie pas que le modèle réussit tous les cas : les échecs restent dans les résultats.

| Exigence | Implémentation ou preuve |
|---|---|
| Quatre niveaux accessibles | `app.py`, sélecteur 0–3 ; `eval.py --levels` |
| Niveau 0 sans documents ni outils | `chef/engine.py`, branches du niveau 0 |
| Découpage justifié | 37 chunks entiers, 30 recettes + 7 règles ; README et rapport |
| Embeddings denses réels | `chef/retrieval.py`, FastEmbed BGE-small 384 dimensions, normalisation et cosinus |
| Pas de troncature du corpus | Audit du tokenizer BGE : maximum 75 tokens, limite du modèle 512 |
| Citations | IDs validés aux niveaux documentaires ; niveau 3 : chaque phrase du plan est affichée avec sa source exacte |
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
| Exactitude et fidélité | Rubriques de relations/négations ; audit indépendant phrase/source exacte, borne prudente explicitée ; aucun score humain inventé |
| Succès sur état final | Oracles indépendants ; lecture du SQL et comparaison exacte des quantités |
| pass^3 | Trois graines pour chacune des 10 tâches ; les trois doivent réussir |
| Tokens et latence | Usage du serveur et horloge monotone ; prompts répétés comptabilisés |
| Une extension | Plan explicite de preuves/actions puis exécution contrôlée, uniquement au niveau 3 ; recherche dense identique |
| Mesure de l’extension contre le niveau 2 | Même modèle, corpus, cas, outils et règles ; absence de gain conservée si observée |
| Choix d’extension motivé par les échecs | Traces initiales qa19/qa11 : contradiction avec la source et action non demandée. Routage corrigé en commun ; plan de preuves/actions mesuré contre le niveau 2 ; voir docs/REVISION.md. |
| Traces JSONL | `results/benchmark/raw.jsonl` ; traces et confirmations de l’interface dans `results/live/` |
| Une commande d’évaluation | `python eval.py`, serveur et dépendances installés ; README pour reprendre ou conserver les résultats livrés |
| README, requirements, exemple d’environnement | `README.md`, `requirements.txt`, `.env.example` |
| Rapport PDF, 4 pages maximum | `deliverables/Rapport_Anti_Waste_Chef.pdf`, vérification du nombre de pages dans le générateur |
| Cinq échecs analysés | Traces réelles sélectionnées dans le rapport ; `deliverables/failure_selection.json` |
| Vidéo de 3 à 5 minutes | `deliverables/Demonstration_Anti_Waste_Chef.mp4`, captures réelles et narration synthétique clairement annoncée |
| Reproductibilité et confidentialité | Manifeste, versions, hash du modèle ; archive sans clés, `.env`, modèles ou dépendances |

Le sujet mentionne une remise au 30 novembre 2026 ; la réalisation a lieu après cette date. La date effective et l’acceptation d’une remise tardive restent à vérifier auprès de l’enseignant.
