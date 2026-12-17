# Modèles et moteur redistribués dans la release

Les fichiers suivants sont des composants tiers conservés dans leur format d’origine. Leurs licences s’appliquent indépendamment du code du projet.

| Composant | Origine | Licence et attribution |
|---|---|---|
| Qwen2.5-1.5B-Instruct, quantification Q4_K_M | [Qwen](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct), [quantification bartowski](https://huggingface.co/bartowski/Qwen2.5-1.5B-Instruct-GGUF) | [Apache 2.0](licenses/Qwen2.5-Apache-2.0.txt) ; attribution Qwen et bartowski |
| BGE-small-en-v1.5, export ONNX quantifié | [BAAI](https://huggingface.co/BAAI/bge-small-en-v1.5), [export Qdrant](https://huggingface.co/Qdrant/bge-small-en-v1.5-onnx-Q) | [MIT / FlagEmbedding](licenses/BGE-MIT.txt), [fiche originale du modèle](licenses/BGE-model-card.md) |
| llama.cpp CPU Windows, b13269 | [Publication officielle](https://github.com/ggml-org/llama.cpp/releases/tag/b13269) | [MIT](licenses/llama.cpp-MIT.txt). Le ZIP officiel conserve aussi sa licence LLVM OpenMP. |

Les poids et le moteur ne sont pas modifiés par ce projet. Le manifeste `release_assets.json` contient leurs empreintes SHA-256. Les dépendances Python et les actions GitHub conservent leurs licences respectives ; elles sont installées depuis leurs sources officielles et ne sont pas incluses dans l’environnement Git.

L'évaluateur optionnel [cross-encoder/nli-deberta-v3-small](https://huggingface.co/cross-encoder/nli-deberta-v3-small) est distribué sous [Apache 2.0](licenses/NLI-Apache-2.0.txt). Les auteurs cross-encoder / Sentence Transformers sont crédités. Le script de téléchargement conserve les poids ONNX originaux, sans modification ni exécution de code distant. Révision, tailles et SHA-256 : `semantic_model.json`. Il est utilisé uniquement pour l'évaluation indépendante.
