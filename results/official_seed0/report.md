# Rapport de campagne

Exécutions : 120 · méthodes : greedy, local_search, cpsat, hybrid · instances : 30.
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
| hybrid | large | 10 | 6 | 60% | 6/10 |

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
| hybrid | small | 10 | 48.705 [48.434–49.080] | 45.5 [31–54] | 3.5 [0–8] | 8 [6–10] | 9 [2–15] | 6.5 [5–9] |
| hybrid | medium | 8 | 53.573 [47.468–59.630] | 118.5 [101–143] | 10 [7–21] | 12 [7–14] | 34.5 [25–49] | 16 [11–19] |
| hybrid | large | 6 | 57.701 [55.519–58.783] | 263.5 [240–302] | 19.5 [10–55] | 13 [10–16] | 78 [70–106] | 27 [25–28] |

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
| hybrid | small_01 | 1/1 | valid | 48.688 | 31 | 3 | 8 | 5 | 5 |
| hybrid | small_02 | 1/1 | valid | 48.435 | 36 | 2 | 8 | 7 | 5 |
| hybrid | small_03 | 1/1 | valid | 48.434 | 40 | 3 | 6 | 6 | 7 |
| hybrid | small_04 | 1/1 | valid | 48.628 | 44 | 0 | 9 | 11 | 6 |
| hybrid | small_05 | 1/1 | valid | 48.636 | 34 | 2 | 8 | 2 | 6 |
| hybrid | small_06 | 1/1 | valid | 48.722 | 48 | 4 | 9 | 10 | 8 |
| hybrid | small_07 | 1/1 | valid | 48.910 | 50 | 7 | 10 | 11 | 6 |
| hybrid | small_08 | 1/1 | valid | 49.080 | 54 | 7 | 9 | 14 | 7 |
| hybrid | small_09 | 1/1 | valid | 48.786 | 49 | 7 | 7 | 15 | 9 |
| hybrid | small_10 | 1/1 | valid | 48.832 | 47 | 8 | 8 | 8 | 7 |
| hybrid | medium_01 | 0/1 | time_limit_exceeded | 61.580 | — | — | — | — | — |
| hybrid | medium_02 | 1/1 | valid | 59.630 | 116 | 7 | 12 | 25 | 16 |
| hybrid | medium_03 | 1/1 | valid | 52.735 | 101 | 15 | 12 | 31 | 11 |
| hybrid | medium_04 | 1/1 | valid | 55.772 | 109 | 9 | 8 | 30 | 15 |
| hybrid | medium_05 | 1/1 | valid | 51.561 | 109 | 9 | 11 | 26 | 16 |
| hybrid | medium_06 | 0/1 | time_limit_exceeded | 60.727 | — | — | — | — | — |
| hybrid | medium_07 | 1/1 | valid | 47.468 | 131 | 21 | 13 | 45 | 18 |
| hybrid | medium_08 | 1/1 | valid | 55.677 | 121 | 11 | 12 | 38 | 19 |
| hybrid | medium_09 | 1/1 | valid | 50.915 | 143 | 14 | 7 | 38 | 16 |
| hybrid | medium_10 | 1/1 | valid | 54.410 | 129 | 8 | 14 | 49 | 16 |
| hybrid | large_01 | 1/1 | valid | 57.701 | 244 | 20 | 13 | 77 | 28 |
| hybrid | large_02 | 1/1 | valid | 58.783 | 240 | 11 | 15 | 73 | 25 |
| hybrid | large_03 | 1/1 | valid | 55.519 | 267 | 19 | 16 | 79 | 25 |
| hybrid | large_04 | 1/1 | valid | 57.949 | 260 | 10 | 10 | 70 | 27 |
| hybrid | large_05 | 0/1 | time_limit_exceeded | 61.164 | — | — | — | — | — |
| hybrid | large_06 | 1/1 | valid | 56.045 | 294 | 24 | 11 | 89 | 27 |
| hybrid | large_07 | 0/1 | time_limit_exceeded | 61.385 | — | — | — | — | — |
| hybrid | large_08 | 0/1 | time_limit_exceeded | 61.235 | — | — | — | — | — |
| hybrid | large_09 | 1/1 | valid | 57.702 | 302 | 55 | 13 | 106 | 28 |
| hybrid | large_10 | 0/1 | time_limit_exceeded | 61.375 | — | — | — | — | — |

## 4. Comparaison à la référence `greedy`

Par instance, médiane des exécutions valides de chaque méthode. Format : améliorations / égalités / dégradations.

| méthode | instances communes | présence | attente | écart charge | ruptures enc. | binômes |
|---|---|---|---|---|---|---|
| local_search | 30 | 29/1/0 | 28/1/1 | 9/16/5 | 26/3/1 | 3/8/19 |
| cpsat | 1 | 0/0/1 | 0/0/1 | 1/0/0 | 0/0/1 | 0/0/1 |
| hybrid | 24 | 23/1/0 | 22/1/1 | 6/15/3 | 20/3/1 | 2/7/15 |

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
| hybrid | medium_01 | 0 | time_limit_exceeded | completed |  |
| cpsat | medium_02 | 0 | time_limit_exceeded | unknown |  |
| cpsat | medium_03 | 0 | time_limit_exceeded | unknown |  |
| cpsat | medium_04 | 0 | time_limit_exceeded | unknown |  |
| cpsat | medium_05 | 0 | time_limit_exceeded | unknown |  |
| cpsat | medium_06 | 0 | time_limit_exceeded | unknown |  |
| hybrid | medium_06 | 0 | time_limit_exceeded | completed |  |
| cpsat | medium_07 | 0 | time_limit_exceeded | unknown |  |
| cpsat | medium_08 | 0 | time_limit_exceeded | unknown |  |
| cpsat | medium_09 | 0 | time_limit_exceeded | unknown |  |
| cpsat | medium_10 | 0 | time_limit_exceeded | unknown |  |
| cpsat | large_01 | 0 | time_limit_exceeded | unknown |  |
| cpsat | large_02 | 0 | time_limit_exceeded | unknown |  |
| cpsat | large_03 | 0 | time_limit_exceeded | unknown |  |
| cpsat | large_04 | 0 | time_limit_exceeded | unknown |  |
| cpsat | large_05 | 0 | time_limit_exceeded | unknown |  |
| hybrid | large_05 | 0 | time_limit_exceeded | completed |  |
| cpsat | large_06 | 0 | time_limit_exceeded | unknown |  |
| cpsat | large_07 | 0 | time_limit_exceeded | unknown |  |
| hybrid | large_07 | 0 | time_limit_exceeded | completed |  |
| cpsat | large_08 | 0 | time_limit_exceeded | unknown |  |
| hybrid | large_08 | 0 | time_limit_exceeded | completed |  |
| cpsat | large_09 | 0 | time_limit_exceeded | unknown |  |
| cpsat | large_10 | 0 | time_limit_exceeded | unknown |  |
| hybrid | large_10 | 0 | time_limit_exceeded | completed |  |
