# Anti-Waste Chef

Projet d’IA générative — parcours Texte — Baptiste Seitz / Victor Bougro.

Assistant en anglais pour utiliser un stock alimentaire synthétique, adapter les portions et préparer une commande de courses simulée. Quatre systèmes restent accessibles dans la même interface et dans `eval.py`.

## Dépôt complet et fichiers volumineux

Le dépôt contient le code, les 30 recettes, le stock synthétique, les tests, les 240 exécutions de référence, le rapport PDF, la vidéo avec sous-titres, les scripts de reproduction et les documents du sujet dans `docs/sujet/`.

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

Une fois les dépendances installées et le serveur actif, avec l’environnement Python du projet activé :

```powershell
python eval.py
```

Ou, sans activer l’environnement :

```powershell
./.venv/Scripts/python.exe eval.py
```

Le programme évalue les niveaux 0 à 3 sur 40 cas. Les 10 tâches sont répétées trois fois (graines 42, 43, 44), soit **240 exécutions**. Les mêmes cas et règles s’appliquent aux quatre niveaux. Chaque tâche utilise un stock et une base vierges. La confirmation est un événement utilisateur scripté explicite et distinct du modèle. La durée du benchmark dépend de la machine ; prévoir plusieurs dizaines de minutes avec un petit CPU.

Dans l’archive de remise, les résultats fournis sont placés dans `results/reference/`. Un simple `python eval.py` crée donc un nouveau `results/benchmark/` sans les écraser. L’interface et le générateur de rapport affichent les références tant qu’un nouveau benchmark n’a pas été créé. Sur le dossier de travail d’origine, les mesures initiales se trouvent déjà dans `results/benchmark/`.

Les résultats livrés sont préservés : si `results/benchmark/raw.jsonl` existe déjà, choisir un autre dossier ou reprendre une exécution incomplète :

```powershell
python eval.py --output results/reproduction
python eval.py --resume
python eval.py --levels 2 --output results/agent_only
```

Une reprise avec un code/corpus/modèle différent est refusée. Ne pas mélanger des résultats provenant de versions ou fournisseurs différents. Les UUID des propositions varient entre exécutions ; les calculs, seuils et graines restent fixes. La génération n’est pas garantie identique bit à bit selon le matériel et le moteur.

```powershell
python -m pytest -q
python scripts/build_report.py
```

`scripts/build_data.py` régénère le corpus et les fixtures d’origine ; ne pas le modifier après avoir observé les résultats pour améliorer artificiellement les scores.

## Les quatre niveaux

| Niveau | Documents | Outils | Recherche |
|---|---|---|---|
| 0 | Aucun | Aucun | Aucune |
| 1 | Extraits citables | Aucun | BGE dense, cosinus, top 5 |
| 2 | Extraits citables | 3 outils | Même recherche dense |
| 3 | Extraits citables | Mêmes 3 outils | Dense + BM25, fusion RRF |

Le même modèle et un protocole JSON commun sont utilisés partout. Le JSON est contraint par un schéma pour limiter les erreurs de format du petit modèle. Pour les niveaux avec documents, le schéma demande aussi une liste de sources choisies par le modèle parmi les IDs effectivement récupérés. Le code valide cette sélection et affiche les citations à la fin de chaque paragraphe ; il ne choisit pas lui-même une source à la place du modèle. La présence d’une citation ne garantit pas sa pertinence sémantique. Les niveaux 0 et 1 ne peuvent jamais appeler les outils. Les niveaux 2 et 3 utilisent une boucle Python écrite sans framework d’agent, bornée à 7 appels et 60 000 tokens cumulés au maximum (estimation préventive conservatrice avant chaque appel). Le coût compte les prompts répétés à chaque tour, pas seulement la réponse finale. Un résultat `step_limit`, `budget_exhausted` ou `error` compte comme échec.

**Extension** : recherche hybride uniquement ; aucun multi-agent, fine-tuning ou mémoire supplémentaire. BM25 et la fusion RRF sont écrits à la main. Le constat exploratoire sur le corpus simple est un effet plafond : la recherche dense retrouve déjà les bonnes sources. Il faut donc lire les mesures de niveau 3 comme une ablation et accepter une éventuelle absence de gain. On ne prétend pas que l’hybride améliore systématiquement le système.

Un diagnostic complémentaire de 10 requêtes contrastives est conservé dans `diagnostics.jsonl` et `results/retrieval_diagnostics.json`. Il mentionne plusieurs recettes et des exclusions explicites. Le dense classe la source d’`egg_sandwich` deuxième dans un cas : c’est un symptôme concret de confusion entre recettes. L’hybride, candidat pour mieux prendre en compte leurs identifiants, ne le corrige pas et ajoute deux régressions : MRR **0,95 → 0,85**. Ces 10 cas ne sont pas mélangés aux 40 cas principaux, et aucun hyperparamètre n’a été ajusté sur leurs résultats. Reproduction : `python scripts/retrieval_diagnostics.py`.

## Corpus et découpage

30 recettes originales générées avec assistance d’IA pour ce projet, 4 fiches de substitution/conversion et 3 règles de fonctionnement : **37 chunks sémantiques**. Une recette entière forme un chunk afin de ne pas séparer ingrédients, portions et méthode. Les textes sont courts et vérifiés contre la limite d’entrée du modèle d’embeddings (512 tokens). Les IDs stables servent aux citations et aux métriques. Les règles culinaires sont des conventions de démonstration ; le corpus n’est pas un guide sanitaire validé.

Le stock, les quantités et les dates sont dans `data/pantry.json`, jamais intégrés aux embeddings. La date de scénario est gelée au **20 novembre 2026** pour la reproductibilité, indépendamment de la date d’exécution. L’eau du robinet est considérée disponible sans limite. Les conversions de masse vers volume sont interdites sans densité. Les œufs sont arrondis à l’unité supérieure au stade du besoin total. Les substitutions sont documentées pour les questions RAG ; elles ne sont pas appliquées automatiquement au plan de courses.

Le modèle d’embeddings est `BAAI/bge-small-en-v1.5` (384 dimensions), exécuté sur CPU via ONNX/FastEmbed. Les vecteurs sont normalisés puis comparés par cosinus. L’index est un tableau NumPy, suffisant pour 37 documents. Le cache est lié au hash du texte et du modèle. La fusion RRF utilise `k=60`, sans ajustement sur le jeu final ; les documents dont le BM25 est nul ne reçoivent pas de vote lexical.

## Évaluation et lecture honnête des scores

- **20 questions documentaires** : rubriques figées de nombres et mots-clés ; une réponse doit aussi déclarer le comportement `answer`. La validité des citations vérifie que les IDs sont réellement dans les sources présentées.
- **5 réponses absentes** : dénégation explicite détectée dans le texte, ou étiquette d’abstention/refus, sans affirmation numérique. Cette règle évite de pénaliser une phrase disant « not provided » simplement parce que le modèle l’a étiquetée `answer`. Elle reste un proxy et ne garantit pas l’absence de toute phrase inventée.
- **10 tâches** : comparaison exacte des ingrédients et quantités manquants avec des oracles écrits indépendamment du calculateur ; lecture du stock, ordre des outils, proposition, absence d’écriture préalable et état SQL final vérifiés.
- **5 requêtes ambiguës/hors sujet** : clarification ou refus attendu.
- **pass^3** : proportion des 10 tâches dont les trois essais réussissent. Ce n’est ni la moyenne des trois essais, ni la probabilité de réussir au moins une fois.

Recall@5 et MRR utilisent les IDs de source attendus, pour les 30 cas ayant une source de référence. Exactitude et fidélité automatiques sont des **proxies**. La fidélité proxy exige exactitude de rubrique, source attendue citée et absence d’ID inconnu ; elle ne prouve pas l’appui de chaque phrase. `human_audit.json` conserve les 80 réponses documentaires pour revue qualitative. Aucune annotation humaine n’est inventée : les champs non revus restent `null`. Il n’y a pas de juge LLM à calibrer dans cette implémentation.

Les moyennes de tokens et latence utilisent les 40 premiers essais de chaque niveau ; les répétitions servent à pass^3. L’initialisation/téléchargement des modèles est exclue de la latence par requête. La première requête peut toutefois payer un cache froid du serveur. Aucun appel n’est remplacé par une réponse enregistrée pendant un benchmark.

## Contrôle des actions

| Outil | Effet | Vérifications |
|---|---|---|
| `read_pantry` | Lecture | Lots non périmés, tri par date |
| `plan_recipe` | Calcul local / proposition en mémoire | ID connu, portions entières 1–20, unités explicites, calcul Decimal |
| `submit_order` | Écriture SQLite simulée | Approbation de cette proposition, même session, stock inchangé, validité 15 min, idempotence |

Le modèle ne peut pas appeler `approve`. Une instruction dans le texte, un paramètre `confirmed=true`, un ID d’une autre session ou un extrait malveillant ne donnent pas d’autorisation. Le bouton affiche les quantités exactes puis accorde l’autorisation côté application. Dès que l’outil répond `awaiting_confirmation`, l’agent s’arrête ; le message final de confirmation est rendu par le code depuis les quantités vérifiées, sans demander au modèle de les recalculer. La commande ne réserve ni ne consomme le stock : plusieurs plans indépendants peuvent utiliser le même stock.

## Arborescence

```text
app.py                     Interface Streamlit
eval.py                    Benchmark reproductible et métriques
chef/llm.py                Client HTTP et schéma de sortie
chef/retrieval.py          Embeddings, cosinus, BM25, RRF
chef/engine.py             Boucle bornée et traces JSONL
chef/tools.py              Schémas d’outils, calculs et contrôle SQL
data/                      Corpus, recettes structurées, stock
tests.jsonl                40 cas et oracles figés
tests/                     Tests unitaires et d’intégration
results/benchmark/         Manifest, réponses, traces, tableau, audit
results/development_protocol/  Essais de développement avant correction JSON
results/development_missing_citations/  Essais avant sélection structurée des sources
results/development_mode_schema/  Essais avant restriction du schéma aux capacités du niveau
deliverables/              Rapport et démonstration
scripts/                   Données, rapport, préparation et vidéo
```

## Références techniques

- [Sujet du projet du Dr Issam Falih](docs/sujet/Projet_IA_Generative_2026_1.pdf) et [proposition initiale de l’équipe](<docs/sujet/theme projet SEITZ BOUGRO.pdf>), conservés dans le dépôt privé.
- [FastEmbed : modèles supportés](https://qdrant.github.io/fastembed/examples/Supported_Models/).
- [API Chat Completions](https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create).
- [llama.cpp : distributions officielles](https://github.com/ggml-org/llama.cpp/releases/tag/b13269).
- [Qwen2.5-1.5B GGUF](https://huggingface.co/bartowski/Qwen2.5-1.5B-Instruct-GGUF).
- [BM25](https://en.wikipedia.org/wiki/Okapi_BM25) ; [Reciprocal Rank Fusion](https://plg.uwaterloo.ca/~gvcormac/cormacksigir09-rrf.pdf).

Les poids, dépendances et binaires gardent leurs propres licences et ne sont pas inclus dans l’archive source.
