# Comprendre et présenter le projet

> Support historique de compréhension v1.1 ; aucune présentation orale n'est prévue. Pour l'extension active, consulter AMELIORATIONS_V1_2.md et le rapport révisé. L'essai hybride décrit plus bas est archivé et n'est pas le niveau 3 courant.

## Le message principal

Nous comparons quatre systèmes avec le même modèle et les mêmes scénarios. Le RAG apporte les connaissances du corpus. Les outils apportent un état vérifiable et des calculs exacts. La confirmation reste contrôlée par l’application. Une technique supplémentaire n’a d’intérêt que si les mesures montrent son apport ; l’absence de gain de l’hybride doit être expliquée honnêtement.

## Les notions à savoir expliquer

**Pourquoi le niveau 0 est-il utile ?** Il mesure ce que le modèle sait faire sans nos données. Une bonne réponse générale n’est pas une preuve que le modèle connaît une recette précise ou le stock de l’utilisateur.

**Qu’est-ce qu’un embedding ?** Un vecteur représentant un texte. Ici, BGE produit 384 nombres. Après normalisation, le produit scalaire correspond au cosinus ; les cinq documents les plus proches sont fournis au modèle.

**Pourquoi une recette entière par chunk ?** Les documents sont courts : au maximum 75 tokens avec le tokenizer utilisé. Garder la recette entière évite de séparer les quantités de leur nombre de portions. Ce choix devra être réévalué pour des documents longs.

**Pourquoi séparer stock et corpus ?** Une recette est relativement stable. Le stock, les quantités et les dates changent. Les intégrer aux embeddings risquerait de donner des informations périmées ; un outil les lit directement.

**Que fait réellement le LLM dans l’agent ?** Il décide quel outil appeler et avec quels arguments. Le code valide le schéma, exécute le calcul ou l’action autorisée et renvoie le résultat au modèle. Ce n’est pas le LLM qui calcule les soustractions finales ou décide qu’une approbation est valable.

**Pourquoi un schéma JSON de génération ?** Le petit modèle confondait les champs de réponse ou omettait les sources. Un schéma adapté au niveau réduit ces erreurs de format. Il ne rend pas les faits automatiquement vrais.

**D’où viennent les citations ?** Le modèle sélectionne les IDs parmi les sources récupérées. Le code vérifie qu’ils existent dans ce contexte et affiche les citations. La validité formelle d’un ID ne démontre pas qu’il étaye chaque phrase.

**Pourquoi la confirmation ne peut-elle pas être un simple argument `confirmed=true` ?** Le modèle pourrait fabriquer cet argument. Ici, seul le bouton côté application appelle `approve`, pour la proposition exacte et la session courante. L’outil de soumission ne sait pas accorder lui-même cette autorisation.

**Exemple de calcul vérifiable.** Pour quatre portions de pâtes à la tomate : 400 g de pâtes et 600 g de tomates. Le stock contient 150 g et 300 g. Il manque donc 250 g de pâtes et 300 g de tomates. L’huile disponible couvre le besoin de 40 ml. Les deux lots de tomates sont utilisés par date croissante.

**Que signifie pass^3 ?** Parmi les dix tâches, combien réussissent les trois essais ? Si une tâche réussit deux essais sur trois, elle échoue à ce critère. Ce score mesure une stabilité plus exigeante que le succès au premier essai.

**Pourquoi mesurer les tokens d’entrée à chaque tour ?** Le modèle reçoit de nouveau le contexte et l’historique des outils. Le coût d’un agent n’est donc pas seulement la longueur de sa phrase finale.

**Que fait BM25 ?** Il classe les documents par correspondance lexicale, en tenant compte de la fréquence des mots, de leur rareté et de la longueur des documents. La fusion RRF combine les rangs dense et lexical, sans additionner directement des scores de natures différentes.

**Que faire si l’extension n’améliore rien ?** Présenter les chiffres. Le corpus est petit et les questions explicites ; le dense peut déjà retrouver toutes les bonnes sources. Ce constat est une limite du protocole et de la justification de l’extension, pas une raison de modifier les tests après coup.

**Les scores sont-ils tous des vérités humaines ?** Non. Les rubriques lexicales, la détection d’abstention et la fidélité aux sources sont des proxies. Les quantités et l’état SQL sont vérifiés exactement par code. Les annotations humaines absentes restent vides dans le fichier d’audit.

## Préparer la remise

Lancer vous-mêmes l’application et lire les cinq échecs du rapport. Vérifier la vidéo et décider si vous conservez la narration synthétique clairement annoncée ou si vous la réenregistrez avec vos voix à partir du script. Relire le corpus et les limites. La réalisation a utilisé une assistance d’IA, ce qui doit être déclaré selon les règles de votre établissement. La date effective et le mode de dépôt sont à confirmer auprès de l’enseignant.
