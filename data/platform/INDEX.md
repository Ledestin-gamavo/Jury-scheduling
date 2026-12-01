# Fichiers pour la plateforme

Campagne source : `results/official_seed0`. Fichiers au format 3.0 lu par la plateforme ; les fichiers 4.0 de la campagne restent la référence.

**Importer uniquement les fichiers de ce dossier** (format 3.0). Les fichiers de `data/processed/instances_v4/` et `results/` sont en 4.0 : la page les refuse.

Importer d'abord `instances/<id>.json`, puis `solutions/<solveur>/<id>__<solveur>__seed0.json`.

Vecteur O1 · O2 · O3 · O4 · O5 = présence · attente · écart de charge · ruptures encadrant · binômes (à minimiser).

| instance | solveur | validateur officiel | plateforme | O1 · O2 · O3 · O4 · O5 | temps |
|---|---|---|---|---|---|
| small_01 | greedy | valide | valide | 39 · 7 · 8 · 7 · 4 | 0.0 s |
| small_01 | local_search | valide | valide | 31 · 3 · 8 · 5 · 5 | 0.4 s |
| small_01 | cpsat | valide | valide | 36 · 20 · 12 · 10 · 9 | 61.0 s |
| small_02 | greedy | valide | valide | 37 · 4 · 8 · 7 · 5 | 0.0 s |
| small_02 | local_search | valide | valide | 36 · 2 · 8 · 7 · 5 | 0.3 s |
| small_02 | cpsat | valide | valide | 44 · 16 · 6 · 12 · 11 | 60.1 s |
| small_03 | greedy | valide | valide | 45 · 2 · 9 · 9 · 5 | 0.0 s |
| small_03 | local_search | valide | valide | 40 · 3 · 6 · 6 · 7 | 0.4 s |
| small_03 | cpsat | invalide (26 erreurs) | invalide | — | 60.3 s |
| small_04 | greedy | valide | valide | 46 · 10 · 9 · 12 · 6 | 0.0 s |
| small_04 | local_search | valide | valide | 44 · 0 · 9 · 11 · 6 | 0.5 s |
| small_04 | cpsat | invalide (28 erreurs) | invalide | — | 60.5 s |
| small_05 | greedy | valide | valide | 39 · 6 · 8 · 9 · 5 | 0.0 s |
| small_05 | local_search | valide | valide | 34 · 2 · 8 · 2 · 6 | 0.5 s |
| small_05 | cpsat | invalide (29 erreurs) | invalide | — | 60.1 s |
| small_06 | greedy | valide | valide | 48 · 12 · 11 · 12 · 6 | 0.0 s |
| small_06 | local_search | valide | valide | 48 · 4 · 9 · 10 · 8 | 0.6 s |
| small_06 | cpsat | invalide (33 erreurs) | invalide | — | 60.1 s |
| small_07 | greedy | valide | valide | 57 · 11 · 10 · 17 · 7 | 0.0 s |
| small_07 | local_search | valide | valide | 50 · 7 · 10 · 11 · 6 | 0.6 s |
| small_07 | cpsat | invalide (35 erreurs) | invalide | — | 60.0 s |
| small_08 | greedy | valide | valide | 61 · 7 · 9 · 13 · 7 | 0.0 s |
| small_08 | local_search | valide | valide | 54 · 7 · 9 · 14 · 7 | 0.6 s |
| small_08 | cpsat | invalide (36 erreurs) | invalide | — | 60.1 s |
| small_09 | greedy | valide | valide | 53 · 38 · 6 · 19 · 6 | 0.0 s |
| small_09 | local_search | valide | valide | 49 · 7 · 7 · 15 · 9 | 1.0 s |
| small_09 | cpsat | invalide (38 erreurs) | invalide | — | 60.1 s |
| small_10 | greedy | valide | valide | 55 · 14 · 9 · 12 · 7 | 0.0 s |
| small_10 | local_search | valide | valide | 47 · 8 · 8 · 8 · 7 | 0.8 s |
| small_10 | cpsat | invalide (37 erreurs) | invalide | — | 60.1 s |
| medium_01 | greedy | valide | valide | 115 · 20 · 12 · 29 · 12 | 0.1 s |
| medium_01 | local_search | valide | valide | 90 · 12 · 11 · 21 · 11 | 6.1 s |
| medium_01 | cpsat | invalide (77 erreurs) | invalide | — | 72.2 s |
| medium_02 | greedy | valide | valide | 126 · 16 · 10 · 31 · 14 | 0.1 s |
| medium_02 | local_search | valide | valide | 116 · 7 · 12 · 25 · 16 | 5.5 s |
| medium_02 | cpsat | invalide (80 erreurs) | invalide | — | 61.0 s |
| medium_03 | greedy | valide | valide | 109 · 17 · 13 · 32 · 13 | 0.1 s |
| medium_03 | local_search | valide | valide | 101 · 15 · 12 · 31 · 11 | 1.9 s |
| medium_03 | cpsat | invalide (82 erreurs) | invalide | — | 61.5 s |
| medium_04 | greedy | valide | valide | 125 · 12 · 12 · 31 · 14 | 0.0 s |
| medium_04 | local_search | valide | valide | 109 · 9 · 8 · 30 · 15 | 2.8 s |
| medium_04 | cpsat | invalide (85 erreurs) | invalide | — | 60.9 s |
| medium_05 | greedy | valide | valide | 135 · 16 · 11 · 38 · 16 | 0.1 s |
| medium_05 | local_search | valide | valide | 109 · 9 · 11 · 26 · 16 | 2.5 s |
| medium_05 | cpsat | invalide (88 erreurs) | invalide | — | 63.7 s |
| medium_06 | greedy | valide | valide | 138 · 13 · 9 · 32 · 13 | 0.0 s |
| medium_06 | local_search | valide | valide | 128 · 9 · 8 · 30 · 15 | 1.9 s |
| medium_06 | cpsat | invalide (98 erreurs) | invalide | — | 69.4 s |
| medium_07 | greedy | valide | valide | 144 · 38 · 13 · 52 · 15 | 0.0 s |
| medium_07 | local_search | valide | valide | 131 · 21 · 13 · 45 · 18 | 1.5 s |
| medium_07 | cpsat | invalide (100 erreurs) | invalide | — | 73.8 s |
| medium_08 | greedy | valide | valide | 155 · 27 · 12 · 49 · 16 | 0.1 s |
| medium_08 | local_search | valide | valide | 121 · 11 · 12 · 38 · 19 | 5.9 s |
| medium_08 | cpsat | invalide (103 erreurs) | invalide | — | 69.9 s |
| medium_09 | greedy | valide | valide | 156 · 32 · 9 · 41 · 14 | 0.1 s |
| medium_09 | local_search | valide | valide | 143 · 14 · 7 · 38 · 16 | 2.7 s |
| medium_09 | cpsat | invalide (105 erreurs) | invalide | — | 69.0 s |
| medium_10 | greedy | valide | valide | 156 · 14 · 14 · 49 · 15 | 0.1 s |
| medium_10 | local_search | valide | valide | 129 · 8 · 14 · 49 · 16 | 4.3 s |
| medium_10 | cpsat | invalide (107 erreurs) | invalide | — | 61.4 s |
| large_01 | greedy | valide | valide | 292 · 39 · 13 · 82 · 27 | 0.2 s |
| large_01 | local_search | valide | valide | 244 · 20 · 13 · 77 · 28 | 6.8 s |
| large_01 | cpsat | invalide (192 erreurs) | invalide | — | 63.4 s |
| large_02 | greedy | valide | valide | 277 · 24 · 15 · 81 · 25 | 0.2 s |
| large_02 | local_search | valide | valide | 240 · 11 · 15 · 73 · 25 | 10.9 s |
| large_02 | cpsat | invalide (198 erreurs) | invalide | — | 62.3 s |
| large_03 | greedy | valide | valide | 287 · 27 · 16 · 82 · 24 | 0.2 s |
| large_03 | local_search | valide | valide | 267 · 19 · 16 · 79 · 25 | 5.5 s |
| large_03 | cpsat | invalide (202 erreurs) | invalide | — | 62.3 s |
| large_04 | greedy | valide | valide | 295 · 27 · 10 · 79 · 27 | 0.2 s |
| large_04 | local_search | valide | valide | 260 · 10 · 10 · 70 · 27 | 8.5 s |
| large_04 | cpsat | invalide (207 erreurs) | invalide | — | 61.9 s |
| large_05 | greedy | valide | valide | 269 · 40 · 14 · 76 · 29 | 0.3 s |
| large_05 | local_search | valide | valide | 232 · 15 · 15 · 74 · 29 | 14.4 s |
| large_05 | cpsat | invalide (212 erreurs) | invalide | — | 61.3 s |
| large_06 | greedy | valide | valide | 306 · 39 · 11 · 89 · 26 | 0.3 s |
| large_06 | local_search | valide | valide | 294 · 24 · 11 · 89 · 27 | 6.8 s |
| large_06 | cpsat | invalide (234 erreurs) | invalide | — | 61.4 s |
| large_07 | greedy | valide | valide | 334 · 78 · 17 · 100 · 26 | 0.2 s |
| large_07 | local_search | valide | valide | 297 · 29 · 17 · 87 · 28 | 13.2 s |
| large_07 | cpsat | invalide (239 erreurs) | invalide | — | 62.2 s |
| large_08 | greedy | valide | valide | 359 · 54 · 9 · 119 · 31 | 0.3 s |
| large_08 | local_search | valide | valide | 286 · 20 · 11 · 107 · 33 | 16.3 s |
| large_08 | cpsat | invalide (243 erreurs) | invalide | — | 61.6 s |
| large_09 | greedy | valide | valide | 329 · 67 · 12 · 109 · 26 | 0.2 s |
| large_09 | local_search | valide | valide | 302 · 55 · 13 · 106 · 28 | 8.5 s |
| large_09 | cpsat | invalide (248 erreurs) | invalide | — | 61.9 s |
| large_10 | greedy | valide | valide | 329 · 50 · 12 · 102 · 29 | 0.4 s |
| large_10 | local_search | valide | valide | 303 · 19 · 10 · 90 · 32 | 12.1 s |
| large_10 | cpsat | invalide (252 erreurs) | invalide | — | 61.6 s |
| small_01 | hybrid | valide | valide | 31 · 3 · 8 · 5 · 5 | 46.8 s |
| small_02 | hybrid | valide | valide | 36 · 2 · 8 · 7 · 5 | 46.1 s |
| small_03 | hybrid | valide | valide | 40 · 3 · 6 · 6 · 7 | 46.1 s |
| small_04 | hybrid | valide | valide | 44 · 0 · 9 · 11 · 6 | 46.2 s |
| small_05 | hybrid | valide | valide | 34 · 2 · 8 · 2 · 6 | 46.2 s |
| small_06 | hybrid | valide | valide | 48 · 4 · 9 · 10 · 8 | 46.3 s |
| small_07 | hybrid | valide | valide | 50 · 7 · 10 · 11 · 6 | 46.4 s |
| small_08 | hybrid | valide | valide | 54 · 7 · 9 · 14 · 7 | 46.4 s |
| small_09 | hybrid | valide | valide | 49 · 7 · 7 · 15 · 9 | 46.4 s |
| small_10 | hybrid | valide | valide | 47 · 8 · 8 · 8 · 7 | 46.6 s |
| medium_01 | hybrid | valide | valide | 90 · 12 · 11 · 21 · 11 | 46.2 s |
| medium_02 | hybrid | valide | valide | 116 · 7 · 12 · 25 · 16 | 51.3 s |
| medium_03 | hybrid | valide | valide | 101 · 15 · 12 · 31 · 11 | 48.7 s |
| medium_04 | hybrid | valide | valide | 109 · 9 · 8 · 30 · 15 | 53.9 s |
| medium_05 | hybrid | valide | valide | 109 · 9 · 11 · 26 · 16 | 49.1 s |
| medium_06 | hybrid | valide | valide | 128 · 9 · 8 · 30 · 15 | 48.4 s |
| medium_07 | hybrid | valide | valide | 131 · 21 · 13 · 45 · 18 | 47.2 s |
| medium_08 | hybrid | valide | valide | 121 · 11 · 12 · 38 · 19 | 67.1 s |
| medium_09 | hybrid | valide | valide | 143 · 14 · 7 · 38 · 16 | 63.0 s |
| medium_10 | hybrid | valide | valide | 129 · 8 · 14 · 49 · 16 | 51.5 s |
| large_01 | hybrid | valide | valide | 244 · 20 · 13 · 77 · 28 | 53.5 s |
| large_02 | hybrid | valide | valide | 240 · 11 · 15 · 73 · 25 | 56.8 s |
| large_03 | hybrid | valide | valide | 267 · 19 · 16 · 79 · 25 | 53.8 s |
| large_04 | hybrid | valide | valide | 260 · 10 · 10 · 70 · 27 | 56.4 s |
| large_05 | hybrid | valide | valide | 232 · 15 · 15 · 74 · 29 | 58.8 s |
| large_06 | hybrid | valide | valide | 294 · 24 · 11 · 89 · 27 | 54.2 s |
| large_07 | hybrid | valide | valide | 302 · 32 · 17 · 87 · 27 | 58.4 s |
| large_08 | hybrid | valide | valide | 306 · 20 · 11 · 109 · 32 | 58.8 s |
| large_09 | hybrid | valide | valide | 302 · 55 · 13 · 107 · 28 | 57.9 s |
| large_10 | hybrid | valide | valide | 303 · 19 · 10 · 90 · 32 | 58.0 s |
| small_01 | annealing | valide | valide | 25 · 1 · 9 · 0 · 5 | 58.0 s |
| small_02 | annealing | valide | valide | 27 · 0 · 8 · 0 · 5 | 58.0 s |
| small_03 | annealing | valide | valide | 28 · 2 · 8 · 2 · 4 | 58.0 s |
| small_04 | annealing | valide | valide | 23 · 0 · 8 · 0 · 5 | 58.0 s |
| small_05 | annealing | valide | valide | 30 · 0 · 11 · 0 · 4 | 58.0 s |
| small_06 | annealing | valide | valide | 32 · 0 · 12 · 4 · 4 | 58.0 s |
| small_07 | annealing | valide | valide | 34 · 5 · 8 · 6 · 7 | 58.0 s |
| small_08 | annealing | valide | valide | 35 · 2 · 9 · 2 · 7 | 58.0 s |
| small_09 | annealing | valide | valide | 43 · 1 · 6 · 7 · 5 | 58.0 s |
| small_10 | annealing | valide | valide | 29 · 0 · 15 · 4 · 4 | 58.0 s |
| medium_01 | annealing | valide | valide | 82 · 2 · 12 · 14 · 15 | 58.0 s |
| medium_02 | annealing | valide | valide | 82 · 6 · 11 · 16 · 16 | 58.0 s |
| medium_03 | annealing | valide | valide | 88 · 1 · 13 · 14 · 11 | 58.0 s |
| medium_04 | annealing | valide | valide | 81 · 1 · 13 · 12 · 12 | 58.0 s |
| medium_05 | annealing | valide | valide | 83 · 7 · 12 · 12 · 12 | 58.0 s |
| medium_06 | annealing | valide | valide | 102 · 4 · 10 · 22 · 14 | 58.0 s |
| medium_07 | annealing | valide | valide | 106 · 1 · 9 · 24 · 15 | 58.0 s |
| medium_08 | annealing | valide | valide | 101 · 4 · 14 · 27 · 15 | 58.0 s |
| medium_09 | annealing | valide | valide | 119 · 4 · 8 · 25 · 20 | 58.0 s |
| medium_10 | annealing | valide | valide | 112 · 1 · 15 · 26 · 20 | 58.0 s |
| large_01 | annealing | valide | valide | 199 · 17 · 17 · 57 · 32 | 58.0 s |
| large_02 | annealing | valide | valide | 197 · 26 · 18 · 54 · 34 | 58.0 s |
| large_03 | annealing | valide | valide | 223 · 17 · 17 · 62 · 24 | 58.0 s |
| large_04 | annealing | valide | valide | 229 · 6 · 10 · 61 · 31 | 58.0 s |
| large_05 | annealing | valide | valide | 206 · 23 · 16 · 54 · 30 | 58.0 s |
| large_06 | annealing | valide | valide | 264 · 6 · 14 · 64 · 31 | 58.0 s |
| large_07 | annealing | valide | valide | 262 · 13 · 18 · 74 · 41 | 58.0 s |
| large_08 | annealing | valide | valide | 257 · 25 · 19 · 82 · 45 | 58.0 s |
| large_09 | annealing | valide | valide | 283 · 14 · 14 · 81 · 34 | 58.0 s |
| large_10 | annealing | valide | valide | 289 · 19 · 14 · 84 · 36 | 58.0 s |
