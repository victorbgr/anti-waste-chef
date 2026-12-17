# Anti-Waste Chef

Projet d’IA générative — parcours Texte — Baptiste Seitz / Victor Bougro.

Assistant en anglais pour utiliser un stock alimentaire synthétique, adapter les portions et préparer une commande de courses simulée. Quatre systèmes restent accessibles dans la même interface et dans `eval.py`.

## Dépôt complet et fichiers volumineux

Le dépôt contient le code, les 30 recettes, le stock synthétique, les tests, les 304 sorties de référence avec provenance, 36 nouveaux essais comparatifs, les 40 références du vérificateur sémantique, le rapport PDF et les documents du sujet. La vidéo sous-titrée de v1.1 est conservée comme démonstration historique ; le [parcours actualisé pour les voix des auteurs](docs/DEMO_V1_2_VOIX.md) prépare le montage final.

La [révision 1.2](docs/AMELIORATIONS_V1_2.md) ajoute une planification adaptative (dépendances, lectures indépendantes, réparation bornée) et un audit sémantique indépendant, avec erreurs et limites publiées. Les références sémantiques attendent une validation humaine.

Les poids du LLM, le cache du modèle d’embeddings et le moteur Windows sont fournis dans la [release v1.0.0](https://github.com/victorbgr/anti-waste-chef/releases/tag/v1.0.0). Leurs noms, tailles et SHA-256 sont dans [le manifeste des modèles](docs/release_assets.json), avec les [licences et attributions](docs/THIRD_PARTY_NOTICES.md). Les dépendances Python sont décrites par les fichiers requirements et les versions de l’environnement de mesure.

## Première installation depuis GitHub

Avec Git et Python 3.11+ installés sous Windows :

```powershell
git clone https://github.com/victorbgr/anti-waste-chef.git
cd anti-waste-chef
./setup_local.ps1
```

Le script installe les dépendances et récupère les composants depuis leurs sources officielles publiques. Pour utiliser exactement les fichiers archivés avec ce projet, télécharger les trois fichiers de runtime de la release dans `release-assets/`, puis :

```powershell
py -3 -m venv .venv
./.venv/Scripts/python.exe -m pip install -r requirements.txt
./.venv/Scripts/python.exe scripts/restore_release_assets.py --assets release-assets
```

Cette alternative vérifie les empreintes des trois fichiers avant leur installation. L’option `--check-only` effectue uniquement les vérifications. Le dépôt et sa release sont privés : leur consultation nécessite un compte autorisé.

## Lancer l’application après installation

Depuis un terminal PowerShell ouvert dans ce dossier :

```powershell
# Terminal 1 : le modèle local reste actif.
./start_model.ps1

# Terminal 2 : interface.
./run_app.ps1
```

Ouvrir http://127.0.0.1:8501. Si les services sont déjà lancés, ouvrir directement cette adresse. Pour arrêter un service lancé au premier plan : Ctrl+C dans son terminal. Si PowerShell bloque un script, lancer directement les commandes Python/exécutable qu’il contient, sans modifier la politique du système.

**Exemple complet (niveau 2 ou 3)** :

> Read my pantry, plan tomato pasta for 4 servings and submit the missing-ingredient shopping proposal for my confirmation.

Résultat attendu : 250 g de pâtes et 300 g de tomates manquants. Aucune commande avant le bouton **Confirm this exact simulated order**. La commande apparaît ensuite dans **Pantry & orders**.

## Installation sur un autre ordinateur

Python 3.11+ et environ 3 Go de disque disponibles sont nécessaires. Aucun GPU ni abonnement n’est requis pour la configuration locale fournie. Sous Windows x64 :

```powershell
py -3 -m venv .venv
./.venv/Scripts/python.exe -m pip install -r requirements.txt
./setup_local.ps1
```

Le script télécharge llama.cpp CPU build b13269 et Qwen2.5-1.5B-Instruct Q4_K_M (~986 Mo), puis BGE-small via FastEmbed. Il ne modifie pas la configuration du système. La première installation nécessite Internet. Ensuite, les modèles du cache local sont réutilisés sans accès au réseau. `requirements-lock.txt` indique les versions exactes des paquets ajoutés sur la machine de mesure ; les paquets déjà fournis par le runtime hôte sont décrits dans `results/environment.json`.

Sous Linux/macOS, installer les dépendances Python et utiliser un serveur llama.cpp adapté à la plateforme, ou un endpoint compatible. Le script Windows n’est pas portable sur ces systèmes.

## Utiliser un autre modèle / une API

Copier `.env.example` vers `.env`, puis définir `LLM_BASE_URL`, `LLM_MODEL`, `LLM_API_KEY`. Le serveur doit supporter Chat Completions et `response_format: json_schema`. Pour Ollama compatible : base `http://127.0.0.1:11434/v1`, modèle installé localement, clé factice `local`. Pour une API externe, renseigner sa clé uniquement dans `.env`. Les documents et prompts seront alors envoyés à ce fournisseur.

Les prix par million de tokens sont optionnels. Sans tarif saisi, le coût monétaire reste `null` : les tokens et la latence sont toujours mesurés. Un modèle local n’a pas de facture API ; son électricité, sa mémoire et son temps machine ne sont pas gratuits pour autant et ne sont pas convertis en euros ici.

## Reproduire les mesures

Après installation et démarrage du serveur, dans l’environnement Python du projet :

```powershell
python eval.py
```

Le script exécute les quatre niveaux et produit `results/benchmark/{manifest.json,raw.jsonl,summary.json,summary.csv,human_audit.json}`. Chaque ligne vient d’une exécution réelle du système ; les gardes communs peuvent répondre sans appel LLM. Aucune réponse enregistrée ne remplace un appel demandé. Les résultats livrés sont séparés dans `results/reference/` pour permettre une nouvelle exécution avec la commande simple.

```powershell
python eval.py --resume
python eval.py --output results/another_run
python -m pytest tests -q
python scripts/check_reference_fingerprint.py
python scripts/compare_revision.py
```

Le manifeste lie code, corpus, scénarios, modèle et endpoint. La reprise refuse aussi un changement des limites de génération, de température ou de modèle d’embeddings. Elle ne constitue pas un verrou de l’ensemble du système d’exploitation ni une garantie de sorties identiques bit pour bit. Les versions et empreintes des modèles sont documentées séparément. Les données synthétiques ont une date figée.

## Ce qui a changé après la revue

1. **Intentions et capacités.** Les niveaux documentaires distinguent question, action, inventaire et recommandation. Une action incomplète demande recette et portions ; une simple question ne peut jamais préparer une commande. Les catégories explicitement absentes du corpus sont refusées sans estimation.
2. **Évaluation plus exigeante.** Les règles vérifient les relations quantité/unité/ingrédient et certaines négations. La clarification et le refus sont jugés dans le texte. Les affirmations sont auditées indépendamment de la validité formelle des citations.
3. **Une extension unique renforcée en v1.2.** Le niveau 3 produit un graphe de dépendances, exécute les lectures indépendantes par vagues et peut réparer le travail restant après une erreur observée. La recherche reste dense. Les prototypes précédents sont archivés.
4. **Anti-gaspillage mesuré.** Un outil de recommandation classe toutes les recettes selon les lots urgents et les achats manquants. Quatre variations de stock/dates ont des résultats attendus indépendants.

Les mesures et sorties initiales restent intactes dans `results/before_revision/`. Leur `regraded_summary.json` utilise le nouveau correcteur ; comparer les anciens scores bruts aux nouveaux mélangerait deux méthodes. `results/revision_comparison.json` rassemble la comparaison sur les 40 cas principaux. Voir [les choix de la révision](docs/REVISION.md).

Les mesures v1.1 et leurs anciennes preuves de provenance restent dans `results/v1_1_reference/`. En v1.2, le tableau conserve explicitement 228 baselines historiques N0-2 et ajoute 76 nouvelles exécutions N3. Il ne prétend pas que ces baselines ont été régénérées avec le nouveau code. La comparaison fraîche avec capacités identiques est dans `results/adaptive_challenge/` : 6 scénarios × 3 graines × 2 niveaux. Les erreurs des prototypes sont conservées dans `results/adaptive_prototype/`. Une nouvelle commande `python eval.py` exécute normalement tous les niveaux.

Un [parcours de démonstration](docs/DEMO.md) fournit les requêtes à essayer et les contrôles à montrer pendant la soutenance.

La [comparaison chiffrée avant/après](docs/RESULTATS_REVISION.md) présente les résultats recalculés, les appels d’outils sur les questions et les quatre scénarios anti-gaspillage.

## Quatre niveaux disponibles

| Niveau | Contexte et exécution |
|---|---|
| 0 | LLM seul : aucun document, outil ou garde fondé sur le catalogue |
| 1 | Recherche dense top 5, réponse libre avec sources, gardes de périmètre et d’intention |
| 2 | Même recherche et gardes + agent ReAct : un appel LLM par décision d’outil |
| 3 | Même recherche et gardes + DAG généré, lectures indépendantes et réparation après erreur |

**Extension : planification adaptative.** Le modèle choisit opérations, arguments et dépendances ; le code valide le graphe, les références aux résultats et les droits. Les lectures indépendantes peuvent partager une vague (2 workers) ; les propositions/écritures restent séquentielles. Deux réparations maximum réutilisent les résultats réussis, avec au plus 8 nœuds par plan et 12 actions. La comparaison N2 utilise une boucle ReAct séquentielle avec les mêmes outils et validateurs. Les contrôles par intention sont partagés ; les réponses documentaires N3 affichent les petits chunks sélectionnés avec leurs citations, dont la pertinence reste évaluée séparément.

Exemple : `Compare spinach omelette and spinach rice for 2 servings. Choose the fewest missing ingredient lines. Do not order.` Le critère de courses minimales favorise le riz ; `Prioritize expiry` favorise l'omelette. La création d'une proposition exige une demande explicite supplémentaire.

## Corpus et recherche

30 recettes originales créées avec assistance d’IA, 7 fiches de règles : unités, substitutions, stock, confirmation et périmètre. Une recette entière forme un chunk (portions, ingrédients et méthode ensemble). Le plus long chunk mesuré fait 75 tokens pour une limite BGE de 512. Les stocks ne sont pas vectorisés.

FastEmbed utilise `BAAI/bge-small-en-v1.5`, 384 dimensions, ONNX/CPU. Les vecteurs normalisés sont comparés par cosinus dans NumPy, adapté aux 37 documents. Le cache d’index dépend du texte et du modèle. BM25/RRF restent dans le code pour reproduire le diagnostic historique `scripts/retrieval_diagnostics.py`, mais aucun niveau actuel ne les active.

## Évaluation et limites des scores

Le jeu principal `tests.jsonl` reste composé de **40 cas** : 20 questions documentaires, 5 absentes, 10 tâches avec oracles de quantités/état final, et 5 demandes ambiguës ou hors sujet. Chaque tâche a trois essais (graines 42, 43, 44), soit 240 exécutions sur les quatre niveaux.

`supplemental.jsonl` ajoute **8 cas distincts**, conservés séparément des mesures principales : 4 scénarios anti-gaspillage à trois graines, 2 actions incomplètes et 2 questions ne devant pas appeler d’outil. Cela porte l’ensemble à **304 exécutions**. Les mêmes cas et stocks sont utilisés à chaque niveau, avec une base vierge par essai.

- **Recherche :** Recall@5 et MRR sur les 30 cas principaux ayant une source attendue.
- **Exactitude :** rubriques explicites de relations et de négations, dans `chef/evaluation.py`. La présence du mot « confirmation » ne suffit plus si la réponse dit qu’elle n’est pas nécessaire. Ces règles ne couvrent pas toute la sémantique du langage.
- **Abstention :** dénégation visible requise ; l’étiquette seule ne suffit pas. Les estimations numériques interdites sont rejetées, mais un ratio documenté 1:1 n’entraîne plus un rejet automatique.
- **Clarification/refus :** texte visible et absence d’appel d’outil. Une réponse étiquetée `abstain` peut constituer un refus valable du hors-sujet.
- **Fidélité vérifiée :** chaque phrase affichée est comparée à sa propre source citée, indépendamment des IDs proposés par le modèle. `faithfulness_verified` exige que toutes les phrases soient des passages exacts. `claim_support_rate` indique la fraction vérifiée. C’est une **borne prudente**, pas une preuve d’entailment générale : une paraphrase correcte reste non vérifiée ; une citation exacte peut ne pas répondre à la question.
- **Agent :** lecture avant calcul, proposition exacte, appel de soumission et état SQL final. La confirmation est un événement utilisateur scripté explicite ; on ne prétend pas mesurer l’interprétation conversationnelle d’un simple « oui ».
- **pass³ :** part des dix tâches qui réussissent à chacun des trois essais.
- **Recommandation :** recette première, lots urgents utilisés et absence de proposition/commande, sur 12 essais par niveau. Les niveaux 0/1 n’ont pas accès au stock.

Le dossier d’audit contient les réponses réelles, les phrases, les sources et les décisions du correcteur. Les champs humains restent `null` tant qu’une personne ne les annote pas : aucun jugement humain n’est simulé. Le correcteur n’utilise pas de juge LLM. Les tests incluent les 20 références positives ainsi que des contradictions et des faux refus.

**Audit sémantique optionnel :** un classifieur NLI distinct du générateur reconnaît paraphrases, contradictions et informations absentes. Le seuil est calibré sur 20 références préparées avec l'IA et évalué sur 20 autres : 80 % à trois classes, 95 % appuyé/autre en validation. Il conserve des faux négatifs et des confusions ; ce score exploratoire n'est pas une validation humaine. Sources, probabilités, normalisation des champs et désaccords sont publiés. [Méthode et limites](docs/AMELIORATIONS_V1_2.md).

```powershell
python scripts/eval_planning.py --output results/planning_benchmark
python -m pip install -r requirements-semantic.txt
python scripts/setup_semantic_judge.py
python scripts/calibrate_semantic_judge.py
python scripts/audit_semantic.py
```

Les tokens et latences du tableau principal utilisent les 40 premiers essais de chaque niveau ; les répétitions servent à pass³. Les réponses de politique sans appel LLM comptent zéro token. L’initialisation/téléchargement est exclue ; les effets du cache, l’ordre des niveaux et la charge du portable limitent les comparaisons de temps. Le jeu reste petit et connu pendant le développement : ce n’est pas une preuve de généralisation.

## Recommandation anti-gaspillage

Exemple en niveau 2 ou 3 :

> Suggest a recipe for 2 servings to use up my pantry, prioritizing soon-expiring products. Do not prepare an order.

`recommend_recipes` calcule toutes les recettes sans créer de proposition. Pour chaque lot non périmé utilisé, à échéance dans trois jours, le score ajoute :

```text
(quantité du lot utilisée / quantité du lot disponible) / (jours restants + 1)
```

Les fractions sont sans unité : on n’additionne pas des grammes et des millilitres. Le classement privilégie le score, puis moins de lignes d’ingrédients manquantes, puis une meilleure couverture moyenne des besoins, puis l’identifiant. Les allocations suivent les dates croissantes. Cette politique est explicite et vérifiable ; elle ne prétend pas calculer des repas optimaux ou la sécurité réelle des aliments.

| Scénario | Changement | Recette attendue en premier |
|---|---|---|
| waste01 | Stock initial, épinards à échéance le jour même | Spinach omelette |
| waste02 | Banane avancée au jour même ; épinards reportés | Banana pancakes |
| waste03 | Seules les tomates sont urgentes | Tomato pasta |
| waste04 | Épinards déjà périmés, poire urgente | Pear crumble |

Une recommandation ne prépare pas de courses. Pour en demander ensuite, envoyer une nouvelle requête avec la recette et les portions. Chaque requête reste indépendante.

## Contrôle des actions

| Outil | Effet | Vérifications |
|---|---|---|
| `read_pantry` | Lecture | Lots non périmés et tri par date |
| `recommend_recipes` | Lecture/calcul | Portions, urgence, couverture, aucun ordre/proposition |
| `plan_recipe` | Calcul et proposition en mémoire | Recette/portions explicites, unités, calcul Decimal |
| `submit_order` | Écriture SQLite simulée | Approbation exacte, session, stock inchangé, 15 minutes, idempotence |

Le modèle ne peut pas appeler `approve`. Un `confirmed=true`, du texte récupéré ou un ID d’une autre session ne lui donnent aucun droit. La boucle est bornée en étapes et tokens ; les erreurs reviennent au modèle. Une réponse libre ne peut pas remplacer un appel d’outil requis. Si le fournisseur omet l’usage, un budget prudent est débité et le coût réel reste inconnu.

L’application n’affiche le bouton que lorsqu’une demande de confirmation a effectivement été obtenue. Les quantités finales viennent du code. Les propositions ne réservent ni ne consomment les stocks. Les substitutions sont expliquées mais ne sont pas automatiquement appliquées aux calculs. Aucun achat ou paiement réel n’est possible.

## Livrables et sources

Pour régénérer les livrables à partir des mesures complètes et de l’application active :

```powershell
python -m pip install -r requirements-demo.txt
# Captures facultatives : Node.js, npm et Edge sont nécessaires sous Windows.
npm install --prefix .cache/demo playwright
$env:PLAYWRIGHT_MODULE = "$PWD/.cache/demo/node_modules/playwright"
node scripts/capture_adaptive.cjs
python scripts/build_report.py
python scripts/package_release.py
```

La vidéo v1.1 utilise la voix Windows SAPI Microsoft Zira et des captures réelles, avec temps d’attente raccourcis. Elle précède le graphe adaptatif ; sa narration doit être remplacée avec les voix des auteurs lors du montage final. Ne pas relancer build_video.py pour présenter ses anciennes scènes comme une démonstration v1.2. Le rapport actualisé refuse une mesure incomplète ou un dépassement de quatre pages.

La capture adaptative utilise par défaut le port 8502 ; définir `CHEF_DEMO_URL` si l'application écoute ailleurs. Pour reconstruire le rapport sur un nouveau benchmark complet, réauditer ses sorties sémantiquement puis utiliser `python scripts/build_report.py --benchmark results/benchmark`.

- `deliverables/` : rapport de quatre pages, vidéo de trois à cinq minutes, sous-titres, script et cinq échecs réels.
- `results/reference/` : 228 baselines archivées + 76 sorties N3 actuelles, manifestes explicites ; `adaptive_challenge/` : comparaison fraîche ; `semantic/` : audit indépendant ; `before_revision/` et `v1_1_reference/` : historiques.
- `chef/policy.py`, `workflow.py`, `evaluation.py`, `semantic.py` : contrôles partagés, extension active, rubriques et audit. `planning.py` conserve les fonctions historiques v1.1.
- [Énoncé](docs/sujet/Projet_IA_Generative_2026_1.pdf) et [proposition](<docs/sujet/theme projet SEITZ BOUGRO.pdf>).
- [FastEmbed](https://qdrant.github.io/fastembed/examples/Supported_Models/), [llama.cpp b13269](https://github.com/ggml-org/llama.cpp/releases/tag/b13269), [Qwen2.5 GGUF](https://huggingface.co/bartowski/Qwen2.5-1.5B-Instruct-GGUF).

Les poids, dépendances et binaires gardent leurs propres licences. Le code, les recettes, les tests et les livrables ont été réalisés avec assistance d’IA ; ils doivent être compris et revus par l’équipe avant remise.

