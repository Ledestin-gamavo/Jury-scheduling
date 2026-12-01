# Rapport de campagne

Exécutions : 150 · méthodes : greedy, local_search, cpsat, hybrid, annealing · instances : 30.
Les métriques viennent du validateur officiel appliqué au fichier exporté ; elles ne portent que sur les exécutions valides dans le budget.

## 1. Faisabilité

| méthode | taille | exécutions | valides | taux | instances ≥1 valide |
|---|---|---|---|---|---|
| greedy | small | 10 | 10 | 100% | 10/10 |
| greedy | medium | 10 | 10 | 100% | 10/10 |
| greedy | large | 10 | 10 | 100% | 10/10 |
| local_search | small | 10 | 10 | 100% | 10/10 |
| local_search | medium | 10 | 10 | 100% | 10/10 |
| local_search | large | 10 | 10 | 100% | 10/10 |
| cpsat | small | 10 | 1 | 10% | 1/10 |
| cpsat | medium | 10 | 0 | 0% | 0/10 |
| cpsat | large | 10 | 0 | 0% | 0/10 |
| hybrid | small | 10 | 10 | 100% | 10/10 |
| hybrid | medium | 10 | 8 | 80% | 8/10 |
| hybrid | large | 10 | 10 | 100% | 10/10 |
| annealing | small | 10 | 10 | 100% | 10/10 |
| annealing | medium | 10 | 10 | 100% | 10/10 |
| annealing | large | 10 | 10 | 100% | 10/10 |

## 2. Temps et qualité (médiane [min–max], exécutions valides)

| méthode | taille | valides | temps (s) | présence | attente | écart charge | ruptures enc. | binômes |
|---|---|---|---|---|---|---|---|---|
| greedy | small | 10 | 0.009 [0.007–0.021] | 47 [37–61] | 8.5 [2–38] | 9 [6–11] | 12 [7–19] | 6 [4–7] |
| greedy | medium | 10 | 0.055 [0.042–0.107] | 136.5 [109–156] | 16.5 [12–38] | 12 [9–14] | 35 [29–52] | 14 [12–16] |
| greedy | large | 10 | 0.242 [0.160–0.368] | 300.5 [269–359] | 39.5 [24–78] | 12.5 [9–17] | 85.5 [76–119] | 26.5 [24–31] |
| local_search | small | 10 | 0.538 [0.281–0.996] | 45.5 [31–54] | 3.5 [0–8] | 8 [6–10] | 9 [2–15] | 6.5 [5–9] |
| local_search | medium | 10 | 2.746 [1.493–6.073] | 118.5 [90–143] | 10 [7–21] | 11.5 [7–14] | 30.5 [21–49] | 16 [11–19] |
| local_search | large | 10 | 9.702 [5.519–16.311] | 276.5 [232–303] | 19.5 [10–55] | 13 [10–17] | 83 [70–107] | 28 [25–33] |
| cpsat | small | 1 | 60.099 | 44 | 16 | 6 | 12 | 11 |
| cpsat | medium | 0 | — | — | — | — | — | — |
| cpsat | large | 0 | — | — | — | — | — | — |
| hybrid | small | 10 | 46.336 [46.082–46.839] | 45.5 [31–54] | 3.5 [0–8] | 8 [6–10] | 9 [2–15] | 6.5 [5–9] |
| hybrid | medium | 8 | 48.891 [46.233–53.895] | 112.5 [90–131] | 9 [7–21] | 11.5 [8–14] | 30 [21–49] | 15.5 [11–18] |
| hybrid | large | 10 | 57.325 [53.495–58.809] | 280.5 [232–306] | 19.5 [10–55] | 13 [10–17] | 83 [70–109] | 27.5 [25–32] |
| annealing | small | 10 | 58.001 [58.001–58.035] | 29.5 [23–43] | 0.5 [0–5] | 8.5 [6–15] | 2 [0–7] | 5 [4–7] |
| annealing | medium | 10 | 58.002 [58.001–58.004] | 94.5 [81–119] | 3 [1–7] | 12 [8–15] | 19 [12–27] | 15 [11–20] |
| annealing | large | 10 | 58.005 [58.004–58.016] | 243 [197–289] | 17 [6–26] | 16.5 [10–19] | 63 [54–84] | 33 [24–45] |

## 3. Détail par instance

| méthode | instance | valides | statuts | temps (s) | présence | attente | écart charge | ruptures enc. | binômes |
|---|---|---|---|---|---|---|---|---|---|
| greedy | small_01 | 1/1 | valid | 0.021 | 39 | 7 | 8 | 7 | 4 |
| greedy | small_02 | 1/1 | valid | 0.007 | 37 | 4 | 8 | 7 | 5 |
| greedy | small_03 | 1/1 | valid | 0.007 | 45 | 2 | 9 | 9 | 5 |
| greedy | small_04 | 1/1 | valid | 0.007 | 46 | 10 | 9 | 12 | 6 |
| greedy | small_05 | 1/1 | valid | 0.010 | 39 | 6 | 8 | 9 | 5 |
| greedy | small_06 | 1/1 | valid | 0.009 | 48 | 12 | 11 | 12 | 6 |
| greedy | small_07 | 1/1 | valid | 0.008 | 57 | 11 | 10 | 17 | 7 |
| greedy | small_08 | 1/1 | valid | 0.010 | 61 | 7 | 9 | 13 | 7 |
| greedy | small_09 | 1/1 | valid | 0.014 | 53 | 38 | 6 | 19 | 6 |
| greedy | small_10 | 1/1 | valid | 0.009 | 55 | 14 | 9 | 12 | 7 |
| greedy | medium_01 | 1/1 | valid | 0.065 | 115 | 20 | 12 | 29 | 12 |
| greedy | medium_02 | 1/1 | valid | 0.107 | 126 | 16 | 10 | 31 | 14 |
| greedy | medium_03 | 1/1 | valid | 0.053 | 109 | 17 | 13 | 32 | 13 |
| greedy | medium_04 | 1/1 | valid | 0.042 | 125 | 12 | 12 | 31 | 14 |
| greedy | medium_05 | 1/1 | valid | 0.056 | 135 | 16 | 11 | 38 | 16 |
| greedy | medium_06 | 1/1 | valid | 0.042 | 138 | 13 | 9 | 32 | 13 |
| greedy | medium_07 | 1/1 | valid | 0.047 | 144 | 38 | 13 | 52 | 15 |
| greedy | medium_08 | 1/1 | valid | 0.060 | 155 | 27 | 12 | 49 | 16 |
| greedy | medium_09 | 1/1 | valid | 0.053 | 156 | 32 | 9 | 41 | 14 |
| greedy | medium_10 | 1/1 | valid | 0.066 | 156 | 14 | 14 | 49 | 15 |
| greedy | large_01 | 1/1 | valid | 0.167 | 292 | 39 | 13 | 82 | 27 |
| greedy | large_02 | 1/1 | valid | 0.191 | 277 | 24 | 15 | 81 | 25 |
| greedy | large_03 | 1/1 | valid | 0.160 | 287 | 27 | 16 | 82 | 24 |
| greedy | large_04 | 1/1 | valid | 0.247 | 295 | 27 | 10 | 79 | 27 |
| greedy | large_05 | 1/1 | valid | 0.263 | 269 | 40 | 14 | 76 | 29 |
| greedy | large_06 | 1/1 | valid | 0.255 | 306 | 39 | 11 | 89 | 26 |
| greedy | large_07 | 1/1 | valid | 0.214 | 334 | 78 | 17 | 100 | 26 |
| greedy | large_08 | 1/1 | valid | 0.344 | 359 | 54 | 9 | 119 | 31 |
| greedy | large_09 | 1/1 | valid | 0.238 | 329 | 67 | 12 | 109 | 26 |
| greedy | large_10 | 1/1 | valid | 0.368 | 329 | 50 | 12 | 102 | 29 |
| local_search | small_01 | 1/1 | valid | 0.379 | 31 | 3 | 8 | 5 | 5 |
| local_search | small_02 | 1/1 | valid | 0.281 | 36 | 2 | 8 | 7 | 5 |
| local_search | small_03 | 1/1 | valid | 0.370 | 40 | 3 | 6 | 6 | 7 |
| local_search | small_04 | 1/1 | valid | 0.500 | 44 | 0 | 9 | 11 | 6 |
| local_search | small_05 | 1/1 | valid | 0.462 | 34 | 2 | 8 | 2 | 6 |
| local_search | small_06 | 1/1 | valid | 0.641 | 48 | 4 | 9 | 10 | 8 |
| local_search | small_07 | 1/1 | valid | 0.614 | 50 | 7 | 10 | 11 | 6 |
| local_search | small_08 | 1/1 | valid | 0.576 | 54 | 7 | 9 | 14 | 7 |
| local_search | small_09 | 1/1 | valid | 0.996 | 49 | 7 | 7 | 15 | 9 |
| local_search | small_10 | 1/1 | valid | 0.781 | 47 | 8 | 8 | 8 | 7 |
| local_search | medium_01 | 1/1 | valid | 6.073 | 90 | 12 | 11 | 21 | 11 |
| local_search | medium_02 | 1/1 | valid | 5.483 | 116 | 7 | 12 | 25 | 16 |
| local_search | medium_03 | 1/1 | valid | 1.945 | 101 | 15 | 12 | 31 | 11 |
| local_search | medium_04 | 1/1 | valid | 2.761 | 109 | 9 | 8 | 30 | 15 |
| local_search | medium_05 | 1/1 | valid | 2.539 | 109 | 9 | 11 | 26 | 16 |
| local_search | medium_06 | 1/1 | valid | 1.864 | 128 | 9 | 8 | 30 | 15 |
| local_search | medium_07 | 1/1 | valid | 1.493 | 131 | 21 | 13 | 45 | 18 |
| local_search | medium_08 | 1/1 | valid | 5.922 | 121 | 11 | 12 | 38 | 19 |
| local_search | medium_09 | 1/1 | valid | 2.732 | 143 | 14 | 7 | 38 | 16 |
| local_search | medium_10 | 1/1 | valid | 4.253 | 129 | 8 | 14 | 49 | 16 |
| local_search | large_01 | 1/1 | valid | 6.836 | 244 | 20 | 13 | 77 | 28 |
| local_search | large_02 | 1/1 | valid | 10.894 | 240 | 11 | 15 | 73 | 25 |
| local_search | large_03 | 1/1 | valid | 5.519 | 267 | 19 | 16 | 79 | 25 |
| local_search | large_04 | 1/1 | valid | 8.490 | 260 | 10 | 10 | 70 | 27 |
| local_search | large_05 | 1/1 | valid | 14.357 | 232 | 15 | 15 | 74 | 29 |
| local_search | large_06 | 1/1 | valid | 6.793 | 294 | 24 | 11 | 89 | 27 |
| local_search | large_07 | 1/1 | valid | 13.172 | 297 | 29 | 17 | 87 | 28 |
| local_search | large_08 | 1/1 | valid | 16.311 | 286 | 20 | 11 | 107 | 33 |
| local_search | large_09 | 1/1 | valid | 8.511 | 302 | 55 | 13 | 106 | 28 |
| local_search | large_10 | 1/1 | valid | 12.074 | 303 | 19 | 10 | 90 | 32 |
| cpsat | small_01 | 0/1 | time_limit_exceeded | 60.959 | — | — | — | — | — |
| cpsat | small_02 | 1/1 | valid | 60.099 | 44 | 16 | 6 | 12 | 11 |
| cpsat | small_03 | 0/1 | no_valid_solution | 60.260 | — | — | — | — | — |
| cpsat | small_04 | 0/1 | time_limit_exceeded | 60.537 | — | — | — | — | — |
| cpsat | small_05 | 0/1 | no_valid_solution | 60.133 | — | — | — | — | — |
| cpsat | small_06 | 0/1 | no_valid_solution | 60.071 | — | — | — | — | — |
| cpsat | small_07 | 0/1 | no_valid_solution | 60.026 | — | — | — | — | — |
| cpsat | small_08 | 0/1 | no_valid_solution | 60.120 | — | — | — | — | — |
| cpsat | small_09 | 0/1 | no_valid_solution | 60.070 | — | — | — | — | — |
| cpsat | small_10 | 0/1 | no_valid_solution | 60.130 | — | — | — | — | — |
| cpsat | medium_01 | 0/1 | time_limit_exceeded | 72.186 | — | — | — | — | — |
| cpsat | medium_02 | 0/1 | time_limit_exceeded | 60.951 | — | — | — | — | — |
| cpsat | medium_03 | 0/1 | time_limit_exceeded | 61.476 | — | — | — | — | — |
| cpsat | medium_04 | 0/1 | time_limit_exceeded | 60.869 | — | — | — | — | — |
| cpsat | medium_05 | 0/1 | time_limit_exceeded | 63.656 | — | — | — | — | — |
| cpsat | medium_06 | 0/1 | time_limit_exceeded | 69.420 | — | — | — | — | — |
| cpsat | medium_07 | 0/1 | time_limit_exceeded | 73.841 | — | — | — | — | — |
| cpsat | medium_08 | 0/1 | time_limit_exceeded | 69.900 | — | — | — | — | — |
| cpsat | medium_09 | 0/1 | time_limit_exceeded | 68.986 | — | — | — | — | — |
| cpsat | medium_10 | 0/1 | time_limit_exceeded | 61.359 | — | — | — | — | — |
| cpsat | large_01 | 0/1 | time_limit_exceeded | 63.383 | — | — | — | — | — |
| cpsat | large_02 | 0/1 | time_limit_exceeded | 62.307 | — | — | — | — | — |
| cpsat | large_03 | 0/1 | time_limit_exceeded | 62.261 | — | — | — | — | — |
| cpsat | large_04 | 0/1 | time_limit_exceeded | 61.948 | — | — | — | — | — |
| cpsat | large_05 | 0/1 | time_limit_exceeded | 61.340 | — | — | — | — | — |
| cpsat | large_06 | 0/1 | time_limit_exceeded | 61.412 | — | — | — | — | — |
| cpsat | large_07 | 0/1 | time_limit_exceeded | 62.193 | — | — | — | — | — |
| cpsat | large_08 | 0/1 | time_limit_exceeded | 61.613 | — | — | — | — | — |
| cpsat | large_09 | 0/1 | time_limit_exceeded | 61.866 | — | — | — | — | — |
| cpsat | large_10 | 0/1 | time_limit_exceeded | 61.623 | — | — | — | — | — |
| hybrid | small_01 | 1/1 | valid | 46.839 | 31 | 3 | 8 | 5 | 5 |
| hybrid | small_02 | 1/1 | valid | 46.117 | 36 | 2 | 8 | 7 | 5 |
| hybrid | small_03 | 1/1 | valid | 46.082 | 40 | 3 | 6 | 6 | 7 |
| hybrid | small_04 | 1/1 | valid | 46.245 | 44 | 0 | 9 | 11 | 6 |
| hybrid | small_05 | 1/1 | valid | 46.186 | 34 | 2 | 8 | 2 | 6 |
| hybrid | small_06 | 1/1 | valid | 46.322 | 48 | 4 | 9 | 10 | 8 |
| hybrid | small_07 | 1/1 | valid | 46.412 | 50 | 7 | 10 | 11 | 6 |
| hybrid | small_08 | 1/1 | valid | 46.351 | 54 | 7 | 9 | 14 | 7 |
| hybrid | small_09 | 1/1 | valid | 46.369 | 49 | 7 | 7 | 15 | 9 |
| hybrid | small_10 | 1/1 | valid | 46.604 | 47 | 8 | 8 | 8 | 7 |
| hybrid | medium_01 | 1/1 | valid | 46.233 | 90 | 12 | 11 | 21 | 11 |
| hybrid | medium_02 | 1/1 | valid | 51.343 | 116 | 7 | 12 | 25 | 16 |
| hybrid | medium_03 | 1/1 | valid | 48.687 | 101 | 15 | 12 | 31 | 11 |
| hybrid | medium_04 | 1/1 | valid | 53.895 | 109 | 9 | 8 | 30 | 15 |
| hybrid | medium_05 | 1/1 | valid | 49.095 | 109 | 9 | 11 | 26 | 16 |
| hybrid | medium_06 | 1/1 | valid | 48.439 | 128 | 9 | 8 | 30 | 15 |
| hybrid | medium_07 | 1/1 | valid | 47.179 | 131 | 21 | 13 | 45 | 18 |
| hybrid | medium_08 | 0/1 | time_limit_exceeded | 67.086 | — | — | — | — | — |
| hybrid | medium_09 | 0/1 | time_limit_exceeded | 62.980 | — | — | — | — | — |
| hybrid | medium_10 | 1/1 | valid | 51.472 | 129 | 8 | 14 | 49 | 16 |
| hybrid | large_01 | 1/1 | valid | 53.495 | 244 | 20 | 13 | 77 | 28 |
| hybrid | large_02 | 1/1 | valid | 56.782 | 240 | 11 | 15 | 73 | 25 |
| hybrid | large_03 | 1/1 | valid | 53.810 | 267 | 19 | 16 | 79 | 25 |
| hybrid | large_04 | 1/1 | valid | 56.368 | 260 | 10 | 10 | 70 | 27 |
| hybrid | large_05 | 1/1 | valid | 58.809 | 232 | 15 | 15 | 74 | 29 |
| hybrid | large_06 | 1/1 | valid | 54.216 | 294 | 24 | 11 | 89 | 27 |
| hybrid | large_07 | 1/1 | valid | 58.367 | 302 | 32 | 17 | 87 | 27 |
| hybrid | large_08 | 1/1 | valid | 58.796 | 306 | 20 | 11 | 109 | 32 |
| hybrid | large_09 | 1/1 | valid | 57.869 | 302 | 55 | 13 | 107 | 28 |
| hybrid | large_10 | 1/1 | valid | 58.012 | 303 | 19 | 10 | 90 | 32 |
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

## 4. Comparaison à la référence `greedy`

Par instance, médiane des exécutions valides de chaque méthode. Format : améliorations / égalités / dégradations.

| méthode | instances communes | présence | attente | écart charge | ruptures enc. | binômes |
|---|---|---|---|---|---|---|
| local_search | 30 | 29/1/0 | 28/1/1 | 9/16/5 | 26/3/1 | 3/8/19 |
| cpsat | 1 | 0/0/1 | 0/0/1 | 1/0/0 | 0/0/1 | 0/0/1 |
| hybrid | 28 | 27/1/0 | 26/1/1 | 8/15/5 | 24/3/1 | 3/8/17 |
| annealing | 30 | 30/0/0 | 28/1/1 | 5/6/19 | 30/0/0 | 10/5/15 |

## 5. Exécutions non valides

| méthode | instance | graine | statut | solveur | erreur |
|---|---|---|---|---|---|
| cpsat | small_01 | 0 | time_limit_exceeded | feasible |  |
| cpsat | small_03 | 0 | no_valid_solution | unknown |  |
| cpsat | small_04 | 0 | time_limit_exceeded | unknown |  |
| cpsat | small_05 | 0 | no_valid_solution | unknown |  |
| cpsat | small_06 | 0 | no_valid_solution | unknown |  |
| cpsat | small_07 | 0 | no_valid_solution | unknown |  |
| cpsat | small_08 | 0 | no_valid_solution | unknown |  |
| cpsat | small_09 | 0 | no_valid_solution | unknown |  |
| cpsat | small_10 | 0 | no_valid_solution | unknown |  |
| cpsat | medium_01 | 0 | time_limit_exceeded | unknown |  |
| cpsat | medium_02 | 0 | time_limit_exceeded | unknown |  |
| cpsat | medium_03 | 0 | time_limit_exceeded | unknown |  |
| cpsat | medium_04 | 0 | time_limit_exceeded | unknown |  |
| cpsat | medium_05 | 0 | time_limit_exceeded | unknown |  |
| cpsat | medium_06 | 0 | time_limit_exceeded | unknown |  |
| cpsat | medium_07 | 0 | time_limit_exceeded | unknown |  |
| cpsat | medium_08 | 0 | time_limit_exceeded | unknown |  |
| cpsat | medium_09 | 0 | time_limit_exceeded | unknown |  |
| cpsat | medium_10 | 0 | time_limit_exceeded | unknown |  |
| cpsat | large_01 | 0 | time_limit_exceeded | unknown |  |
| cpsat | large_02 | 0 | time_limit_exceeded | unknown |  |
| cpsat | large_03 | 0 | time_limit_exceeded | unknown |  |
| cpsat | large_04 | 0 | time_limit_exceeded | unknown |  |
| cpsat | large_05 | 0 | time_limit_exceeded | unknown |  |
| cpsat | large_06 | 0 | time_limit_exceeded | unknown |  |
| cpsat | large_07 | 0 | time_limit_exceeded | unknown |  |
| cpsat | large_08 | 0 | time_limit_exceeded | unknown |  |
| cpsat | large_09 | 0 | time_limit_exceeded | unknown |  |
| cpsat | large_10 | 0 | time_limit_exceeded | unknown |  |
| hybrid | medium_08 | 0 | time_limit_exceeded | completed |  |
| hybrid | medium_09 | 0 | time_limit_exceeded | completed |  |
