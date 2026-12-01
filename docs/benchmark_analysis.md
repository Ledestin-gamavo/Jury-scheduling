# Analyse des benchmarks

## Méthodes comparées

| Identifiant | Méthode | Rôle |
|---|---|---|
| `greedy` | Greedy Solver | Baseline constructive |
| `greedy_local_search` | Greedy puis Local Search | Heuristique améliorée |
| `cpsat` | CP-SAT Solver | Optimisation par programmation par contraintes |
| `hybrid` | Hybrid Solver | Orchestration des trois composants |

Chaque exécution est identifiée par l'instance, la méthode, la répétition et la
graine aléatoire. Les paramètres de configuration doivent être conservés avec
les résultats de l'expérience (voir `docs/experimentation_protocol.md`).

## Indicateurs

- Taux de validité : proportion d'exécutions validées par `SolutionValidator`.
- Durée : temps écoulé de la méthode, en secondes.
- Nombre de séances : volume de séances présentes dans la solution.
- Qualité : les cinq métriques v4.0, toutes à minimiser.

Les métriques ne sont agrégées que pour les solutions valides. Une solution
invalide ne reçoit aucune valeur de métrique. La moyenne des cinq métriques ne
doit pas être présentée comme un objectif institutionnel : les unités et
échelles diffèrent et le contrat n'impose aucune pondération.

## Exécution

```python
from benchmarking import BenchmarkConfig, BenchmarkRunner, PerformanceReport

result = BenchmarkRunner(BenchmarkConfig(
    repetitions=5,
    random_seeds=(13, 29, 47, 61, 83),
    run_cpsat=True,
    cpsat_time_limit=60,
    local_search_iterations=500,
    output_path="data/benchmarks/results.csv",
)).run(instances)

PerformanceReport(result.rows).write_markdown("reports/benchmark_report.md")
```

Pour séparer le coût de démarrage et le coût d'optimisation, lancer les mêmes
campagnes avec les mêmes graines et budgets, en évitant de mélanger les
instances ou versions de configuration dans une seule comparaison.

## Interprétation

1. Vérifier d'abord le taux de validité.
2. Comparer les temps sur toutes les exécutions.
3. Comparer les vecteurs de métriques uniquement sur les solutions valides.
4. Rapporter médiane, dispersion et meilleures valeurs en complément des
   moyennes pour les campagnes finales.
5. Pour CP-SAT, conserver le statut, la borne et le gap issus du rapport natif.
6. Ne conclure à une supériorité que sur les instances et budgets effectivement
   mesurés.

## Limites

Le runner stocke les temps, statuts, validité et métriques normalisées. Les
détails natifs propres à CP-SAT restent accessibles dans les rapports retournés
par `CPSATSolver` et `HybridSolver`; ils doivent être archivés séparément si
l'analyse porte sur les bornes ou les statistiques internes du moteur.
