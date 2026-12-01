# Protocole expérimental

Implémentation : [src/benchmarking/campaign.py](../src/benchmarking/campaign.py)
(exécution) et [campaign_report.py](../src/benchmarking/campaign_report.py)
(synthèse). CLI : [scripts/run_benchmarks.py](../scripts/run_benchmarks.py).

## Règles communes (section 5 du sujet)

| Règle | Mise en œuvre |
|---|---|
| Budget de 60 s mural par méthode et instance | `--budget 60` (défaut). Le chronomètre démarre **après** la lecture de l'instance et couvre pré-traitement, construction du modèle, solution initiale et recherche. Greedy arrête sa réparation à l'échéance ; CP-SAT ne reçoit que le temps restant après la construction de son modèle. |
| Lecture, export, validation et visualisation hors budget, mais mesurées | colonnes `load_seconds`, `export_seconds`, `validation_seconds` |
| Même machine, même limite de threads | `--threads 1` (défaut) ; machine et versions dans `environment.json` |
| Graines 0, 1, 2, 3, 4 pour les méthodes stochastiques | `--seeds` (défaut 0 1 2 3 4). Greedy, la recherche locale et CP-SAT sont tous pilotés par une graine. |
| Paramètres figés avant la campagne finale | paramètres par défaut des `*Config`, recopiés dans `environment.json` |
| Échecs visibles | une ligne par exécution, même en cas d'erreur, de planning incomplet ou de dépassement |

## Déroulement d'une exécution

1. Lecture de l'instance (hors budget).
2. Résolution sous budget, via la méthode enregistrée dans `METHODS`.
3. Export du planning en JSON v4.0 : `solutions/<méthode>/<instance>__<méthode>__seed<g>.json`.
4. Validation du **fichier exporté** par le validateur officiel :
   `validation/<méthode>/….json` (verdict, erreurs, métriques).
5. Ligne ajoutée immédiatement à `runs.jsonl`, puis à `runs.csv`.

Une exécution est **valide** si le validateur officiel accepte le fichier
**et** si le temps de résolution respecte le budget (tolérance de mesure de 0,5 s).

## Colonnes du journal

`instance_id`, `size_group`, `method`, `seed`, `budget_seconds`,
`load_seconds`, `construction_seconds`, `search_seconds`, `solve_seconds`,
`time_to_first_valid_seconds`, `export_seconds`, `validation_seconds`,
`solver_status` (statut natif), `stop_status` (`valid`,
`no_valid_solution`, `time_limit_exceeded`, `error`), `within_budget`,
`official_valid`, `valid`, `num_errors`, les cinq métriques, `teacher_session_counts`,
`solution_file`, `validation_file`, `instance_file`, plus les colonnes propres à
chaque méthode (`detail_*`) et, en cas d'erreur, `error` et `traceback`.

## Analyse (fichier `report.md`)

1. **Faisabilité** par méthode et taille : taux d'exécutions valides et nombre
   d'instances avec au moins une solution valide.
2. **Temps et qualité** : médiane et étendue `[min–max]` du temps et des cinq
   critères, sur les exécutions valides.
3. **Détail par instance**.
4. **Comparaison à la référence (Greedy)** : sur les instances où les deux
   méthodes ont une solution valide, on compte par critère les améliorations,
   égalités et dégradations de la médiane. Le nombre d'instances communes est
   indiqué.
5. **Exécutions non valides**, listées une par une.

Aucune pénalité d'échec n'est mélangée aux métriques.

## Conclusions admissibles

- « Aucune solution trouvée dans le budget » ne veut **pas** dire « irréalisable ».
  Pour les instances générées, la solvabilité est prouvée par le planning
  témoin ([instance_generation.md](instance_generation.md)).
- Une solution améliorée n'est pas forcément optimale. L'optimalité ne se
  revendique qu'avec un statut `OPTIMAL` de CP-SAT, relatif à son modèle.

## Commandes

```bash
# Instances générées, Greedy, protocole complet
python scripts/run_benchmarks.py --manifest data/generated/manifest.json --methods greedy \
    --output results/greedy_generated

# 30 instances officielles (une fois placées dans data/, voir data/raw/manifest.json)
python scripts/run_benchmarks.py --manifest data/raw/manifest.json --methods greedy local_search cpsat \
    --output results/official
```

`BenchmarkRunner` (`src/benchmarking/benchmark_runner.py`) reste disponible
pour une comparaison rapide en mémoire, mais il ne suit pas ce protocole : ni
export, ni validation des fichiers, ni budget commun. Il ne doit pas servir aux
résultats du rapport.

## Données

- **Instances officielles** : listées dans `data/raw/manifest.json` (30
  instances, avec leurs empreintes sha256). Leurs fichiers JSON ne sont **pas**
  dans le dépôt ; ils doivent être ajoutés avant la campagne finale.
- **Instances générées** : `data/generated/` (20 instances, de *demo* à
  *stress*), solvables par construction. Elles servent au développement, aux
  tests et aux premiers essais. Elles ne remplacent pas le benchmark officiel.
