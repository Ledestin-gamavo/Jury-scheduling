# Jury Scheduling

Composition des jurys et planification des pré-soutenances (en ligne) et des
soutenances finales (en salle), conformément au contrat de données **v4.0**
([references/schema_contract.md](references/schema_contract.md)).

- Méthode de référence : **Greedy** (MRV, réparation bornée).
- Méthodes d'optimisation : recherche locale, CP-SAT (OR-Tools), hybride.
- Le validateur officiel [references/validator.py](references/validator.py)
  fait foi : les métriques publiées sont recalculées par lui sur les fichiers exportés.

## Installation

Python 3.10 ou supérieur. Node.js est facultatif : il sert seulement au
contrôle automatique de la plateforme.

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1          # Windows PowerShell  (Linux/macOS : source .venv/bin/activate)
pip install -r requirements.txt
pip install -e ".[dev,visualization]"
```

## Démarrage rapide

```bash
python -m pytest -q                                   # 107 tests
python scripts/generate_instances.py                  # 20 instances solvables -> data/generated/
python scripts/run_benchmarks.py --manifest data/generated/manifest.json \
       --methods greedy --output results/greedy_generated   # graines 0-4, budget 60 s
python scripts/validate_solution.py <instance.json> <solution.json>
```

Le rapport de campagne est écrit dans `results/<campagne>/report.md`. On y
trouve la faisabilité, la médiane et l'étendue des temps et des critères, le
détail par instance, la comparaison à Greedy et la liste des échecs.

## Plateforme de visualisation du cours

La page <https://ratheil.info/outils/soutenances/> lit le format 3.0. Pour
l'utiliser :

```bash
python scripts/visualizer.py fetch
python scripts/visualizer.py convert <instance.json> <solution.json>...   # copies 3.0
python scripts/visualizer.py check   <instance.json> <solution.json>...   # plateforme contre validateur officiel
python scripts/visualizer.py serve                                         # http://127.0.0.1:8765/visualiseur.html
```

Détails : [docs/visualizer_platform.md](docs/visualizer_platform.md).

## Figures

```bash
python scripts/render_visualizations.py <instance.json> <solution.json> \
       --output-dir reports/figures/<nom> --teacher <id> --room <id>
```

Les figures produites sont un Gantt, un tableau de bord, la vue d'un
enseignant et la vue d'une salle (Matplotlib).

## Utilisation en Python

```python
from parsers import load_instance
from solvers.greedy import GreedyConfig, GreedySolver
from exporters import export_solution_json
from validation import official_validate_files

instance = load_instance("data/generated/instances/small_balanced_01.json")
report = GreedySolver(GreedyConfig(random_seed=0, time_limit_seconds=60)).solve_with_report(instance)
export_solution_json(report.solution, "outputs/solution.json")
print(official_validate_files("data/generated/instances/small_balanced_01.json", "outputs/solution.json"))
```

## Organisation

| Dossier | Rôle |
|---|---|
| `src/parsers`, `src/core` | lecture stricte du JSON et objets métier immuables |
| `src/preprocessing` | disponibilités, binômes admissibles, migration 3.0 → 4.0 |
| `src/validation` | validateur interne (H1–H21) et accès au validateur officiel |
| `src/metrics` | critères O1–O5 |
| `src/solvers` | `greedy`, `local_search`, `annealing`, `cpsat`, `hybrid` |
| `src/generation` | générateur d'instances solvables par construction |
| `src/benchmarking` | campagne conforme au protocole et rapports |
| `src/exporters`, `src/visualization` | JSON/CSV, conversion pour la plateforme, figures |
| `data/raw` | manifeste des 30 instances officielles (fichiers à ajouter) |
| `data/generated` | instances générées, témoins, manifeste |
| `results/` | journaux, solutions et rapports de validation des campagnes |

## Documentation

- [docs/constraints_catalog.md](docs/constraints_catalog.md) : contraintes H0–H21, objectifs O1–O5, traçabilité code et tests
- [docs/cop_formulation.md](docs/cop_formulation.md) : modèle formel et représentation CP-SAT
- [docs/metrics_definition.md](docs/metrics_definition.md) : définitions exactes des critères
- [docs/solver_greedy.md](docs/solver_greedy.md) : méthode de référence et premiers résultats
- [docs/solver_annealing.md](docs/solver_annealing.md) : recuit simulé (meilleurs résultats actuels)
- [docs/visualizer_platform.md](docs/visualizer_platform.md) : tests sur la plateforme du cours
- [docs/experimentation_protocol.md](docs/experimentation_protocol.md) : protocole et journal
- [docs/instance_generation.md](docs/instance_generation.md) : générateur
- [docs/current_progress.md](docs/current_progress.md) : état d'avancement

## Données officielles

`data/raw/manifest.json` liste les 30 instances du benchmark (avec leurs
sha256), mais leurs fichiers ne sont pas dans le dépôt. Il faut les copier
dans `data/` comme l'indique le manifeste, puis lancer
`python scripts/benchmark_all.py`. Les instances générées servent au
développement ; elles ne remplacent pas le benchmark officiel.
