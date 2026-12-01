# Rapport de campagne

Exécutions : 100 · méthodes : greedy · instances : 20.
Les métriques viennent du validateur officiel appliqué au fichier exporté ; elles ne portent que sur les exécutions valides dans le budget.

## 1. Faisabilité

| méthode | taille | exécutions | valides | taux | instances ≥1 valide |
|---|---|---|---|---|---|
| greedy | demo | 5 | 5 | 100% | 1/1 |
| greedy | small | 35 | 32 | 91% | 7/7 |
| greedy | medium | 30 | 25 | 83% | 5/6 |
| greedy | large | 25 | 25 | 100% | 5/5 |
| greedy | stress | 5 | 5 | 100% | 1/1 |

## 2. Temps et qualité (médiane [min–max], exécutions valides)

| méthode | taille | valides | temps (s) | présence | attente | écart charge | ruptures enc. | binômes |
|---|---|---|---|---|---|---|---|---|
| greedy | demo | 5 | 0.002 [0.002–0.015] | 11 [9–12] | 1 [0–2] | 7 [6–8] | 0 [0–1] | 2 [2–3] |
| greedy | small | 32 | 0.005 [0.002–0.010] | 40 [20–49] | 27 [6–47] | 8.5 [5–13] | 7 [1–14] | 7 [5–11] |
| greedy | medium | 25 | 0.029 [0.019–0.056] | 132 [105–187] | 61 [28–120] | 14 [9–16] | 38 [27–67] | 15 [12–32] |
| greedy | large | 25 | 0.255 [0.078–0.896] | 457 [229–615] | 185 [125–542] | 14 [13–21] | 150 [70–248] | 43 [27–83] |
| greedy | stress | 5 | 0.994 [0.955–1.077] | 758 [732–768] | 177 [146–223] | 14 | 238 [224–244] | 70 [66–70] |

## 3. Détail par instance

| méthode | instance | valides | statuts | temps (s) | présence | attente | écart charge | ruptures enc. | binômes |
|---|---|---|---|---|---|---|---|---|---|
| greedy | demo_easy_01 | 5/5 | valid | 0.002 [0.002–0.015] | 11 [9–12] | 1 [0–2] | 7 [6–8] | 0 [0–1] | 2 [2–3] |
| greedy | small_balanced_01 | 5/5 | valid | 0.003 [0.002–0.003] | 23 [20–23] | 11 [6–19] | 6 [5–7] | 2 [2–4] | 6 [5–7] |
| greedy | small_benchmark_01 | 5/5 | valid | 0.006 [0.005–0.006] | 40 [37–42] | 28 [25–47] | 9 [7–10] | 9 [7–9] | 8 [6–9] |
| greedy | small_benchmark_02 | 5/5 | valid | 0.006 [0.005–0.009] | 42 [38–43] | 31 [20–41] | 7 [6–8] | 6 [3–7] | 7 [6–8] |
| greedy | small_benchmark_03 | 5/5 | valid | 0.007 [0.005–0.008] | 44 [42–49] | 28 [11–32] | 10 [9–12] | 14 [11–14] | 8 [6–11] |
| greedy | small_constrained_01 | 2/5 | no_valid_solution, valid | 0.016 [0.004–0.022] | 28.5 [28–29] | 27 | 13 | 7 | 6.5 [6–7] |
| greedy | small_easy_01 | 5/5 | valid | 0.004 [0.004–0.005] | 32 [27–34] | 7 [6–8] | 8 [7–9] | 2 [1–4] | 5 |
| greedy | small_tight_01 | 5/5 | valid | 0.006 [0.005–0.010] | 40 | 36 | 9 | 12 | 10 |
| greedy | medium_balanced_01 | 5/5 | valid | 0.023 [0.022–0.028] | 124 [117–133] | 32 [28–38] | 15 [14–15] | 35 [27–38] | 14 [12–14] |
| greedy | medium_benchmark_01 | 5/5 | valid | 0.023 [0.022–0.030] | 123 [120–132] | 46 [43–70] | 13 [13–15] | 37 [34–41] | 14 [14–15] |
| greedy | medium_benchmark_02 | 5/5 | valid | 0.025 [0.019–0.037] | 108 [105–115] | 61 [44–84] | 9 [9–10] | 29 [27–31] | 14 [12–16] |
| greedy | medium_benchmark_03 | 5/5 | valid | 0.045 [0.036–0.056] | 150 [147–152] | 72 [54–97] | 14 [14–15] | 48 [46–50] | 19 [17–20] |
| greedy | medium_constrained_01 | 5/5 | valid | 0.040 [0.038–0.052] | 183 [179–187] | 119 [94–120] | 14 [13–16] | 65 [62–67] | 29 [26–32] |
| greedy | medium_tight_01 | 0/5 | no_valid_solution | 0.542 [0.438–0.589] | — | — | — | — | — |
| greedy | large_balanced_01 | 5/5 | valid | 0.080 [0.078–0.081] | 233 [229–239] | 151 [139–160] | 19 [17–21] | 79 [70–86] | 29 [27–31] |
| greedy | large_benchmark_01 | 5/5 | valid | 0.349 [0.321–0.430] | 490 [482–498] | 182 [166–242] | 14 | 158 [153–163] | 44 [43–49] |
| greedy | large_benchmark_02 | 5/5 | valid | 0.255 [0.245–0.454] | 457 [441–471] | 237 [212–246] | 14 [14–16] | 150 [147–157] | 45 [41–46] |
| greedy | large_benchmark_03 | 5/5 | valid | 0.179 [0.176–0.209] | 382 [365–397] | 157 [125–185] | 14 [13–14] | 131 [121–132] | 35 [33–36] |
| greedy | large_constrained_01 | 5/5 | valid | 0.496 [0.459–0.896] | 600 [599–615] | 524 [449–542] | 17 [17–18] | 234 [233–248] | 78 [73–83] |
| greedy | stress_balanced_01 | 5/5 | valid | 0.994 [0.955–1.077] | 758 [732–768] | 177 [146–223] | 14 | 238 [224–244] | 70 [66–70] |

## 5. Exécutions non valides

| méthode | instance | graine | statut | solveur | erreur |
|---|---|---|---|---|---|
| greedy | small_constrained_01 | 1 | no_valid_solution | incomplete |  |
| greedy | small_constrained_01 | 2 | no_valid_solution | incomplete |  |
| greedy | small_constrained_01 | 3 | no_valid_solution | incomplete |  |
| greedy | medium_tight_01 | 0 | no_valid_solution | incomplete |  |
| greedy | medium_tight_01 | 1 | no_valid_solution | incomplete |  |
| greedy | medium_tight_01 | 2 | no_valid_solution | incomplete |  |
| greedy | medium_tight_01 | 3 | no_valid_solution | incomplete |  |
| greedy | medium_tight_01 | 4 | no_valid_solution | incomplete |  |
