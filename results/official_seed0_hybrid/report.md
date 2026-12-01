# Rapport de campagne

Exécutions : 30 · méthodes : hybrid · instances : 30.
Les métriques viennent du validateur officiel appliqué au fichier exporté ; elles ne portent que sur les exécutions valides dans le budget.

## 1. Faisabilité

| méthode | taille | exécutions | valides | taux | instances ≥1 valide |
|---|---|---|---|---|---|
| hybrid | small | 10 | 10 | 100% | 10/10 |
| hybrid | medium | 10 | 8 | 80% | 8/10 |
| hybrid | large | 10 | 10 | 100% | 10/10 |

## 2. Temps et qualité (médiane [min–max], exécutions valides)

| méthode | taille | valides | temps (s) | présence | attente | écart charge | ruptures enc. | binômes |
|---|---|---|---|---|---|---|---|---|
| hybrid | small | 10 | 46.336 [46.082–46.839] | 45.5 [31–54] | 3.5 [0–8] | 8 [6–10] | 9 [2–15] | 6.5 [5–9] |
| hybrid | medium | 8 | 48.891 [46.233–53.895] | 112.5 [90–131] | 9 [7–21] | 11.5 [8–14] | 30 [21–49] | 15.5 [11–18] |
| hybrid | large | 10 | 57.325 [53.495–58.809] | 280.5 [232–306] | 19.5 [10–55] | 13 [10–17] | 83 [70–109] | 27.5 [25–32] |

## 3. Détail par instance

| méthode | instance | valides | statuts | temps (s) | présence | attente | écart charge | ruptures enc. | binômes |
|---|---|---|---|---|---|---|---|---|---|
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

## 5. Exécutions non valides

| méthode | instance | graine | statut | solveur | erreur |
|---|---|---|---|---|---|
| hybrid | medium_08 | 0 | time_limit_exceeded | completed |  |
| hybrid | medium_09 | 0 | time_limit_exceeded | completed |  |
