# Rapport de campagne

Exécutions : 30 · méthodes : annealing · instances : 30.
Les métriques viennent du validateur officiel appliqué au fichier exporté ; elles ne portent que sur les exécutions valides dans le budget.

## 1. Faisabilité

| méthode | taille | exécutions | valides | taux | instances ≥1 valide |
|---|---|---|---|---|---|
| annealing | small | 10 | 10 | 100% | 10/10 |
| annealing | medium | 10 | 10 | 100% | 10/10 |
| annealing | large | 10 | 10 | 100% | 10/10 |

## 2. Temps et qualité (médiane [min–max], exécutions valides)

| méthode | taille | valides | temps (s) | présence | attente | écart charge | ruptures enc. | binômes |
|---|---|---|---|---|---|---|---|---|
| annealing | small | 10 | 58.001 [58.001–58.035] | 29.5 [23–43] | 0.5 [0–5] | 8.5 [6–15] | 2 [0–7] | 5 [4–7] |
| annealing | medium | 10 | 58.002 [58.001–58.004] | 94.5 [81–119] | 3 [1–7] | 12 [8–15] | 19 [12–27] | 15 [11–20] |
| annealing | large | 10 | 58.005 [58.004–58.016] | 243 [197–289] | 17 [6–26] | 16.5 [10–19] | 63 [54–84] | 33 [24–45] |

## 3. Détail par instance

| méthode | instance | valides | statuts | temps (s) | présence | attente | écart charge | ruptures enc. | binômes |
|---|---|---|---|---|---|---|---|---|---|
| annealing | small_01 | 1/1 | valid | 58.035 | 25 | 1 | 9 | 0 | 5 |
| annealing | small_02 | 1/1 | valid | 58.002 | 27 | 0 | 8 | 0 | 5 |
| annealing | small_03 | 1/1 | valid | 58.001 | 28 | 2 | 8 | 2 | 4 |
| annealing | small_04 | 1/1 | valid | 58.003 | 23 | 0 | 8 | 0 | 5 |
| annealing | small_05 | 1/1 | valid | 58.001 | 30 | 0 | 11 | 0 | 4 |
| annealing | small_06 | 1/1 | valid | 58.005 | 32 | 0 | 12 | 4 | 4 |
| annealing | small_07 | 1/1 | valid | 58.001 | 34 | 5 | 8 | 6 | 7 |
| annealing | small_08 | 1/1 | valid | 58.001 | 35 | 2 | 9 | 2 | 7 |
| annealing | small_09 | 1/1 | valid | 58.001 | 43 | 1 | 6 | 7 | 5 |
| annealing | small_10 | 1/1 | valid | 58.001 | 29 | 0 | 15 | 4 | 4 |
| annealing | medium_01 | 1/1 | valid | 58.001 | 82 | 2 | 12 | 14 | 15 |
| annealing | medium_02 | 1/1 | valid | 58.004 | 82 | 6 | 11 | 16 | 16 |
| annealing | medium_03 | 1/1 | valid | 58.003 | 88 | 1 | 13 | 14 | 11 |
| annealing | medium_04 | 1/1 | valid | 58.003 | 81 | 1 | 13 | 12 | 12 |
| annealing | medium_05 | 1/1 | valid | 58.002 | 83 | 7 | 12 | 12 | 12 |
| annealing | medium_06 | 1/1 | valid | 58.002 | 102 | 4 | 10 | 22 | 14 |
| annealing | medium_07 | 1/1 | valid | 58.002 | 106 | 1 | 9 | 24 | 15 |
| annealing | medium_08 | 1/1 | valid | 58.002 | 101 | 4 | 14 | 27 | 15 |
| annealing | medium_09 | 1/1 | valid | 58.004 | 119 | 4 | 8 | 25 | 20 |
| annealing | medium_10 | 1/1 | valid | 58.002 | 112 | 1 | 15 | 26 | 20 |
| annealing | large_01 | 1/1 | valid | 58.005 | 199 | 17 | 17 | 57 | 32 |
| annealing | large_02 | 1/1 | valid | 58.004 | 197 | 26 | 18 | 54 | 34 |
| annealing | large_03 | 1/1 | valid | 58.006 | 223 | 17 | 17 | 62 | 24 |
| annealing | large_04 | 1/1 | valid | 58.004 | 229 | 6 | 10 | 61 | 31 |
| annealing | large_05 | 1/1 | valid | 58.007 | 206 | 23 | 16 | 54 | 30 |
| annealing | large_06 | 1/1 | valid | 58.004 | 264 | 6 | 14 | 64 | 31 |
| annealing | large_07 | 1/1 | valid | 58.006 | 262 | 13 | 18 | 74 | 41 |
| annealing | large_08 | 1/1 | valid | 58.007 | 257 | 25 | 19 | 82 | 45 |
| annealing | large_09 | 1/1 | valid | 58.004 | 283 | 14 | 14 | 81 | 34 |
| annealing | large_10 | 1/1 | valid | 58.016 | 289 | 19 | 14 | 84 | 36 |

## 5. Exécutions non valides

Aucune.
