# Provenance des résultats

- `reference/` : tableau livré, 228 sorties historiques v1.1 N0-2 et 76 sorties actuelles N3. Le manifeste ne les attribue pas toutes au même code. `human_audit.json` conserve des champs humains vides.
- `adaptive_core/` : 76 nouvelles exécutions N3, cas principaux et supplémentaires inchangés.
- `adaptive_challenge/` : 36 nouvelles exécutions N2/N3 avec mêmes capacités, stock, validateurs et incidents déclarés. C'est la comparaison fraîche pour l'extension adaptative.
- `semantic/` : calibration (20 références IA), validation disjointe (20), matrices de confusion et audit de toutes les réponses documentaires. Les prédictions ne sont pas des labels humains.
- `adaptive_core_prototype/` : essai interrompu avant correction de la réutilisation des nœuds achevés ; version du workflow vérifiée contre son empreinte de génération. Exclu des taux finaux.
- `adaptive_prototype/` : essais de développement avec différents prompts et erreurs conservées. Exclu des taux finaux.
- `v1_1_reference/` : copie inchangée des données finales précédentes, complétée par leurs analyses et environnement historiques.
- `before_revision/`, `planning_prototype/`, `planning_sentence_prototype/` : expériences antérieures, avec étapes et rubriques indiquées dans leurs manifestes.
- `extension_analysis.json` : analyse actuelle par catégorie et challenge frais ; les temps historiques ne sont pas contrôlés.
- `baseline_equivalence.json`, `revision_comparison.json`, `retrieval_diagnostics.json`, `smoke.jsonl`, anciens contrôles média/archive : preuves historiques de v1.1 et des prototypes, conservées pour traçabilité. La preuve AST ancienne ne s'applique pas au nouveau graphe.
- `unit_tests.txt`, `environment.json` : tests et environnement de la dernière révision. `live/`, ignoré dans Git, contient les sessions de l'application.

Les reprises de mesure refusent une empreinte de source/configuration différente. Les prototypes ne doivent pas être fusionnés dans un score final. Les latences incluent les appels de modèle et d'outils, pas les téléchargements ou le chargement initial. Aucune mesure n'est présentée comme une validation humaine.
