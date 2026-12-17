# Résultats de la révision

> Comparaison historique v1.1. Pour v1.2, consulter [AMELIORATIONS_V1_2.md](AMELIORATIONS_V1_2.md), `results/reference/manifest.json`, `results/adaptive_challenge/` et `results/semantic/`.

Scores principaux sur les mêmes 40 cas. La colonne initiale est recalculée avec le correcteur final : elle ne reprend pas les anciennes rubriques. Les 8 cas supplémentaires restent séparés.

| Mesure | N2 initial, recalculé | N2 corrigé | N3 plan puis exécution |
|---|---:|---:|---:|
| Exactitude (20 questions) | 75 % | 90 % | 95 % |
| Abstention (5 cas) | 40 % | 100 % | 100 % |
| Clarification/refus (5 cas) | 20 % | 100 % | 100 % |
| Tâches au premier essai (10 cas) | 100 % | 100 % | 100 % |
| pass³ (10 tâches × 3 essais) | 100 % | 100 % | 100 % |
| Toutes les phrases vérifiées mot pour mot | 15 % | 30 % | 95 % |
| Tokens moyens | 3078 | 1626 | 885 |
| Latence moyenne, secondes | 23.4 | 12.7 | 12.2 |

La vérification mot pour mot est une borne prudente de fidélité. Une paraphrase correcte peut rester non vérifiée ; une citation exacte peut être hors sujet. Cette mesure ne remplace donc pas l’exactitude ni une revue humaine. Les caches, l’ordre des niveaux et la charge du portable limitent les comparaisons de latence.

## Déclenchements d’outils sur les questions documentaires

- Initial : 9/20 questions ont déclenché au moins une tentative d’outil.
- Corrigé : 0/20 questions ont déclenché au moins une tentative d’outil.

## Anti-gaspillage : scénarios supplémentaires

| Scénario | Recette attendue | Succès N2 | Succès N3 |
|---|---|---:|---:|
| waste01 | spinach_omelette | 3/3 | 3/3 |
| waste02 | banana_pancakes | 3/3 | 3/3 |
| waste03 | tomato_pasta | 3/3 | 3/3 |
| waste04 | pear_crumble | 3/3 | 3/3 |

La réussite vérifie aussi les lots urgents exacts et l’absence de création d’une proposition ou commande.

## Coût du plan

- Niveau 2 : 3.00 appels LLM par tâche, 4990 tokens et 37.5 s en moyenne au premier essai.
- Niveau 3 : 1.00 appels LLM par tâche, 1083 tokens et 13.1 s en moyenne au premier essai.

Les gardes de périmètre/intention sont partagés par les niveaux documentaires et peuvent agir sans LLM. Leurs succès ne sont pas attribués au seul modèle. Le jeu reste petit et connu pendant le développement.

## Traçabilité

- `results/reference/raw.jsonl` : réponses et traces, avec le correcteur final.
- `raw_generation.jsonl`, `original_metrics.jsonl`, `original_evaluation.py` : sorties et notation avant correction des faux négatifs.
- `generation_source_hashes.json`, `generation_manifest.json` et manifeste final : preuve qu’aucun texte, outil, état d’action, token ou temps de génération n’a été modifié.
- `human_audit.json` : audit des phrases ; champs humains non annotés laissés à null.
- `results/unit_tests.txt` : sortie réelle des tests métier, correcteurs et interface.
