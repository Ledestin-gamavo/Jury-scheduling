# Plateforme de visualisation

La plateforme du cours, <https://ratheil.info/outils/soutenances/>, est un
**visualiseur local** : une page HTML et JavaScript qui lit une instance et une
solution, affiche horaires, salles et jurys, signale les conflits et calcule
les cinq scores. Elle ne résout rien et n'envoie aucune donnée.

## Format : la plateforme attend la version 3.0

La page refuse les fichiers 4.0. Les deux formats ne diffèrent que par :

| | v4.0 (projet) | v3.0 (plateforme) |
|---|---|---|
| `schema_version` | `"4.0"` | `"3.0"` |
| `rooms[].capacity` | absent | obligatoire, entier ≥ 4 |

[src/exporters/visualizer_export.py](../src/exporters/visualizer_export.py)
produit une copie 3.0 sans toucher aux décisions : version changée et
`capacity: 4` ajouté aux salles. En cas de divergence, le validateur Python
v4.0 fait foi.

## Utilisation : des instances officielles à la plateforme

```bash
# 1. Instances officielles (4.0) -> data/processed/instances_v4/ (+ manifest.json)
python scripts/migrate_instances.py data/raw/instances_originales data/processed/instances_v4

# 2. Résolution par chaque solveur (graine 0, budget 60 s)
python scripts/run_benchmarks.py --manifest data/processed/instances_v4/manifest.json \
    --methods greedy local_search annealing cpsat hybrid --seeds 0 --output results/official_seed0

# 3. Conversion 3.0 + contrôle plateforme/officiel -> data/platform/
python scripts/visualizer.py pack results/official_seed0

# 4. Serveur local de la page
python scripts/visualizer.py serve          # http://127.0.0.1:8765/visualiseur.html
```

`data/platform/` contient :

```
instances/<id>.json                                 instance 3.0 (une par instance officielle)
solutions/<solveur>/<id>__<solveur>__seed0.json     solution 3.0 (greedy, local_search, annealing, cpsat, hybrid)
INDEX.md                                            verdicts officiel et plateforme, O1–O5, temps
```

Dans la page : **Instance** → choisir `instances/<id>.json` ; **Solution** →
choisir `solutions/<solveur>/<id>__<solveur>__seed0.json`. Pour comparer deux
solveurs sur la même instance, garder l'instance et changer seulement la
solution. Une solution marquée invalide dans `INDEX.md` est aussi rejetée par
la page, qui liste alors les conflits.

Pour un fichier isolé : `python scripts/visualizer.py convert <instance> <solutions…>`
écrit les copies 3.0 dans `tools/visualiseur/imports/`.

## Contrôle automatique : plateforme contre validateur officiel

`python scripts/visualizer.py check <instance> <solutions…>` exécute le moteur
de la page (`structuralInstance`, `structuralSolution`, `analyze`) dans Node
([scripts/visualizer_engine.cjs](../scripts/visualizer_engine.cjs)) et compare
son verdict et ses scores à ceux du validateur officiel.

Résultat sur la campagne Greedy des instances générées : **100 plannings sur
100 concordants** (même verdict, même vecteur), y compris les 8 plannings
incomplets que les deux outils rejettent. Le test
`tests/test_visualizer_export.py` refait ce contrôle quand la page et Node
sont présents.

`tools/visualiseur/` est ignoré par git : la page appartient au cours et se
retélécharge avec `fetch`.
