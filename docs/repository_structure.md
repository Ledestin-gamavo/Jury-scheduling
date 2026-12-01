# Structure du Dépôt (Repository Structure)

Ce document détaille l'organisation de l'arborescence officielle du projet. Tout ajout de dossier doit être reporté ici.

## Arborescence Complète

```text
Jury-scheduling/
├── README.md
├── LICENSE
├── .gitignore
├── requirements.txt
├── pyproject.toml
├── data/
│   ├── raw/
│   │   ├── instances_originales/
│   │   ├── manifest.csv
│   │   └── manifest.json
│   ├── processed/
│   │   └── instances_v4/
│   ├── generated/              # instances générées (solvables par construction)
│   │   ├── instances/
│   │   ├── witnesses/          # plannings témoins (preuves de solvabilité)
│   │   ├── manifest.json
│   │   └── manifest.csv
│   ├── solutions/
│   │   ├── greedy/
│   │   ├── cpsat/
│   │   └── hybrid/
│   └── benchmarks/
│       └── benchmark_results.csv
├── docs/
│   ├── project_overview.md
│   ├── repository_structure.md
│   ├── architecture.md
│   ... (autres fichiers de documentation)
├── scripts/
│   ├── generate_instances.py   # génération de la suite d'instances
│   ├── run_benchmarks.py       # campagne conforme au protocole
│   ├── benchmark_all.py        # campagne finale (toutes méthodes)
│   ├── generate_report.py      # rapport Markdown depuis runs.jsonl
│   ├── validate_solution.py    # validateur officiel + interne
│   ├── migrate_instances.py    # 3.0 → 4.0
│   ├── render_visualizations.py
│   ├── visualizer.py           # plateforme du cours (fetch, convert, check, serve)
│   └── visualizer_engine.cjs   # moteur de la plateforme exécuté par Node
├── notebooks/
│   ├── 01_instance_analysis.ipynb
│   ├── 02_greedy_analysis.ipynb
│   ├── 03_local_search_analysis.ipynb
│   ├── 04_cpsat_analysis.ipynb
│   ├── 05_hybrid_analysis.ipynb
│   └── 06_benchmark_analysis.ipynb
├── src/
│   ├── core/
│   │   ├── __init__.py
│   │   ├── teacher.py
│   │   ├── student.py
│   │   ├── room.py
│   │   ├── session.py
│   │   ├── solution.py
│   │   ├── instance.py
│   │   └── enums.py
│   ├── parsers/
│   ├── preprocessing/
│   ├── validation/
│   ├── metrics/
│   ├── solvers/
│   │   ├── greedy/
│   │   ├── cpsat/
│   │   ├── local_search/
│   │   ├── annealing/          # recuit simulé
│   │   └── hybrid/
│   ├── generation/             # générateur d'instances
│   ├── benchmarking/           # campaign.py (protocole), campaign_report.py
│   ├── exporters/
│   ├── visualization/
│   └── utils/
├── tests/
├── results/                    # campagnes : runs.jsonl/csv, solutions/, validation/, report.md
├── reports/figures/            # figures des plannings commentés
├── tools/visualiseur/          # page de la plateforme (ignorée par git)
└── references/