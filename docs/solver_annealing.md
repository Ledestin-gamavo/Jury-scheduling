# Recuit simulé

Module : [src/solvers/annealing/](../src/solvers/annealing/) · méthode de
campagne : `annealing` (Greedy, puis recuit sur le reste des 60 s).

## Pourquoi

La recherche locale n'accepte que des mouvements améliorants. Sur les instances
officielles, elle s'arrête dans un optimum local en 0,5 à 10 s, et lui laisser
plus de temps ne change rien (`small_01` : 52 après 0,4 s comme après 30 s).
Le critère dominant, O1 (jours de présence), ne baisse que si plusieurs
séances d'un enseignant changent de jour : un mouvement isolé est souvent
dégradant, donc refusé.

Le recuit accepte temporairement des dégradations et utilise ainsi tout le
budget.

## Algorithme

```
T0   calibré : une dégradation moyenne est acceptée avec la probabilité 0,3
T(t) = T0 · 0,001^(t / durée)              refroidissement géométrique sur le budget
tant que le temps n'est pas écoulé :
    tirer un échantillon de mouvements (5 voisinages de la recherche locale)
    pour chaque mouvement, dans un ordre aléatoire :
        s'il est faisable (MoveOperator.is_feasible, règles de Greedy) :
            delta = score(voisin) − score(courant)
            accepter si delta ≤ 0, ou avec la probabilité exp(−delta / T)
            dès qu'un mouvement est accepté : régénérer l'échantillon
    mémoriser la meilleure solution
    après 2 000 mouvements acceptés sans nouveau meilleur : repartir du meilleur
retourner la meilleure solution, confirmée par SolutionValidator
```

- **Réutilisation :** voisinages, opérateur de mouvements et état du planning
  viennent de `solvers.local_search` et `solvers.greedy` ; aucune règle métier
  n'est dupliquée.
- **Garanties :** solution retournée jamais pire que l'entrée et validée ;
  entrée invalide renvoyée telle quelle (`invalid_input`).
- **Objectif :** `total_score` (somme pondérée de O1–O5, poids 1 par défaut),
  comme la recherche locale et CP-SAT.

## Paramètres (`AnnealingConfig`)

| paramètre | défaut | rôle |
|---|---|---|
| `time_limit_seconds` | 60 | durée de la recherche, qui fixe aussi le refroidissement |
| `initial_temperature` | `None` | `T0` ; calibré automatiquement si `None` |
| `initial_acceptance` | 0,3 | probabilité d'acceptation d'une dégradation moyenne au départ |
| `final_temperature_ratio` | 0,001 | `T_fin / T0` |
| `restart_after` | 2 000 | retour au meilleur après ce nombre d'acceptations sans progrès |
| `max_moves_per_neighborhood` | 10 | taille de l'échantillon par voisinage |
| `max_iterations` | `None` | plafond de mouvements acceptés (sert aux tests reproductibles) |

Le résultat dépend du temps machine : deux exécutions avec la même graine
peuvent différer, sauf avec `max_iterations`.

## Premiers résultats (graine 0, 55 s, score pondéré à minimiser)

| instance | Greedy | recherche locale | recuit |
|---|---|---|---|
| small_01 | 65 | 52 | **32** |
| medium_01 | 188 | 145 | **113** |
| large_01 | 453 | 382 | **332** |

Pour comparaison, CP-SAT avec warm start, 8 cœurs et 120 s atteint 50 sur
`small_01`.

**Campagne sur les 30 instances officielles** (graine 0, 60 s, 1 thread ;
médianes, `results/official_seed0/report.md`) : 30/30 valides, 58 s au plus.

| taille | méthode | O1 présence | O2 attente | O3 écart charge | O4 ruptures | O5 binômes |
|---|---|---|---|---|---|---|
| small | recherche locale | 45,5 | 3,5 | 8 | 9 | 6,5 |
| small | recuit | **29,5** | **0,5** | 8,5 | **2** | **5** |
| medium | recherche locale | 118,5 | 10 | 11,5 | 30,5 | 16 |
| medium | recuit | **94,5** | **3** | 12 | **19** | 15 |
| large | recherche locale | 276,5 | 19,5 | 13 | 83 | 28 |
| large | recuit | **243** | **17** | 16,5 | **63** | 33 |

Face à Greedy, le recuit améliore O1 et O4 sur les 30 instances, O2 sur 28.
**Compromis :** il dégrade O3 (19 instances sur 30) et O5 (15 sur 30), surtout
sur les grandes instances. C'est l'effet de la somme à poids égaux, où O1 pèse
le plus : regrouper les présences charge davantage certains enseignants et
multiplie les binômes. Une autre pondération (ou un ordre lexicographique)
changerait ce compromis.

## Tests

`tests/test_annealing.py` : validité (validateur interne et officiel), jamais
pire que l'entrée, amélioration de Greedy, limite de temps, reproductibilité
avec plafond d'itérations, entrée invalide, contrôle de la configuration,
intégration à la campagne.
