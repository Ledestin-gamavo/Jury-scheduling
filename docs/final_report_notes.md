# Notes pour le rapport final

## Présentation du problème

Présenter le problème comme une planification de séances de pré-soutenance en
ligne et de soutenance finale en salle, avec ressources humaines, étudiants,
salles, disponibilités, périodes communes et continuité du jury.

Le contrat v4.0 (`references/schema_contract.md`) fait foi pour la définition
des données et des contraintes. Ne pas introduire de règle supplémentaire sans
source institutionnelle explicite.

## Modélisation et résolution

Décrire séparément :
- le modèle métier et le format JSON v4.0 ;
- les contraintes dures contrôlées par `SolutionValidator` ;
- les cinq critères de qualité ;
- Greedy, Local Search, CP-SAT et leur orchestration Hybrid.

Préciser que Greedy et Local Search sont des heuristiques. Pour CP-SAT, ne
revendiquer une optimalité que lorsque le statut natif est `OPTIMAL`.

## Expériences

Pour chaque instance, publier :
- identifiant et taille ;
- graines, répétitions et limites de temps ;
- taux de solutions valides ;
- temps de calcul ;
- vecteurs des cinq métriques ;
- statut CP-SAT et gap lorsqu'ils existent.

Ne comparer les métriques que pour des solutions valides. Présenter les
moyennes avec une mesure de dispersion et conserver les résultats bruts.

## Reproductibilité

Archiver le commit, la version Python, les versions de dépendances, les
configurations, les graines et les fichiers d'entrée. Les résultats doivent
pouvoir être régénérés avec les commandes du README.

## Limites à documenter

Les performances dépendent de la taille et de la structure des instances, des
budgets de calcul et des paramètres. La somme pondérée utilisée par certains
composants est une scalarisation technique, non une pondération définie par le
contrat.
