# État d'avancement

Mise à jour : 1ᵉʳ décembre 2026.

## Fait et vérifié

| Élément | État | Preuve |
|---|---|---|
| Modèle et contraintes H0–H21, objectifs O1–O5 | numérotation unique | [constraints_catalog.md](constraints_catalog.md), [cop_formulation.md](cop_formulation.md) |
| Validateur interne | conforme au validateur officiel | `test_constraint_cases.py` (un cas par contrainte, rejeté par les deux validateurs), `test_official_agreement.py` |
| Métriques | identiques à l'officiel sur des instances non triviales | `test_official_agreement.py` |
| Génération d'instances | 20 instances solvables (demo → stress), manifeste et témoins | [instance_generation.md](instance_generation.md), `data/generated/` |
| Greedy (référence) | budget de 60 s respecté ; 92/100 exécutions valides sur les instances générées | `results/greedy_generated/report.md` |
| Campagne conforme au protocole | graines 0–4, budget commun, export, validation officielle des fichiers, journal par exécution | [experimentation_protocol.md](experimentation_protocol.md) |
| Budget CP-SAT | inclut la construction du modèle | `test_cpsat_budget_includes_model_construction` |
| Plateforme du cours | conversion 4.0 → 3.0, serveur local, contrôle automatique : 100/100 plannings concordants | [visualizer_platform.md](visualizer_platform.md) |
| Scripts | `generate_instances`, `run_benchmarks`, `benchmark_all`, `generate_report`, `validate_solution`, `migrate_instances`, `render_visualizations`, `visualizer` | `test_scripts.py` |
| Tests | 107 tests, tous verts (`python -m pytest -q`) | — |

## Premiers résultats : Greedy sur les instances générées

Campagne : 20 instances × graines 0 à 4, budget 60 s, 1 thread.

- Faisabilité : demo 5/5, small 32/35, medium 25/30, large 25/25, stress 5/5.
- Échecs sur deux instances **solvables** : `small_constrained_01` (3 graines
  sur 5) et `medium_tight_01` (5 sur 5). Greedy s'arrête avec un planning
  incomplet en moins d'une seconde.
- Temps : médiane ≤ 1 s jusqu'à 328 étudiants.
- La graine change nettement la qualité. Sur `medium_benchmark_02`, O2 varie de
  44 à 84 selon la graine, ce qui justifie des méthodes d'amélioration.

Plannings commentés : `reports/figures/greedy/medium_benchmark_02_seed{0,1}/`.

## Reste à faire

1. **Instances officielles** : les 30 fichiers du manifeste `data/raw/manifest.json`
   sont absents du dépôt. Il faut les placer dans `data/` (ou dans
   `data/raw/instances_originales/` puis les migrer), vérifier leurs sha256,
   puis lancer `python scripts/benchmark_all.py`.
2. **Recherche locale et CP-SAT** : lancer la campagne avec `--methods local_search cpsat`,
   puis mesurer la taille du modèle CP-SAT sur les grandes instances.
3. **Hybride** : il n'a pas de budget global et abandonne si Greedy échoue. Il
   n'est pas encore enregistré dans la campagne.
4. **Greedy** : sur les instances tendues, la réparation s'arrête au bout de
   50 tours, bien avant le budget. Tout changement de paramètre doit être
   décidé avant la campagne finale.
5. Rapport (8 à 12 pages) et support de restitution.
