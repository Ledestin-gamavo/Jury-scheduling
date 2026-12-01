# Génération d'instances

Code : [src/generation/](../src/generation/). CLI :
[scripts/generate_instances.py](../scripts/generate_instances.py).
Sorties : `data/generated/{instances,witnesses}/` et `manifest.{json,csv}`.

## Principe : solvable par construction

1. Tirer domaines, enseignants (rôles, domaines), étudiants (domaine,
   encadrant, admissibilité) et salles.
2. Construire un **planning témoin** complet sur un calendrier vierge, en
   respectant H1–H21 avec un plafond nominal de 4 séances par jour et par
   enseignant. Si un étudiant ne trouve pas de place, l'horizon est agrandi
   d'un jour dans la phase en cause et la construction recommence.
3. Dériver les **disponibilités** : chaque créneau utilisé par le témoin est
   disponible. D'autres plages (par demi-journée) sont ajoutées au hasard
   selon la densité de la variante.
4. Fixer les **plafonds** : charge journalière maximale du témoin, plus la
   marge de la variante.

Le témoin respecte donc toutes les contraintes de l'instance produite : elle
est solvable. Avant écriture, le script vérifie que l'instance passe
`validate_instance` officiel et le parser du projet, et que le témoin passe
`validate_solution` officiel. Les témoins sont rangés à part : ce sont des
preuves de solvabilité, jamais des entrées des solveurs.

## Tailles

| Taille | Étudiants | Domaines | Salles (équilibrée) | Créneaux/jour | Champ `size` |
|---|---|---|---|---|---|
| demo | 5 | 2 | 2 | 6 | `demo` |
| small | 10–20 | 3 | 2 | 8 | `small` |
| medium | 30–80 | 4 | 3 | 8 | `medium` |
| large | 100–250 | 5 | 5 | 10 | `large` |
| stress | 301–360 | 6 | 8 | 10 | `large` (le contrat ne connaît pas `stress`) |

## Variantes

| Variante | Densité ens. | Densité étud. | Marge plafond | Enseignants/étudiant | Enseignants rares |
|---|---|---|---|---|---|
| A. `easy` | 0.85 | 0.90 | +3 | 0.45 | 0 % |
| B. `balanced` | 0.60 | 0.70 | +2 | 0.40 | 10 % |
| C. `constrained` | 0.35 | 0.45 | +1 | 0.33 | 20 % |
| D. `tight` (quasi impossible mais solvable) | 0.12 | 0.20 | 0 | 0.30 | 30 % |
| E. `benchmark` | 0.55 | 0.65 | +1 | 0.40 | 10 % |

Dans toutes les variantes :

- les rôles sont tirés parmi président seul, examinateur seul, les deux
  (« polyvalent »), ou aucun (encadrant seulement, environ 8 %) ;
- environ 60 % des enseignants sont spécialisés (un domaine) et 40 %
  polyvalents (2 ou 3 domaines) ;
- chaque domaine a au moins 2 examinateurs et l'instance a au moins 3
  présidents ;
- l'encadrant d'un étudiant couvre son domaine et les encadrements sont
  répartis ;
- l'instance mélange admissibles et non-admissibles ;
- la première salle est très disponible (95 %) et la dernière fortement
  contrainte (30 % au plus).

## Écarts avec la demande initiale

Le schéma v4.0 interdit tout champ inconnu. Les instances n'ont donc **pas**
de nom d'enseignant. Le rôle « BOTH » s'écrit
`"eligible_roles": ["examiner", "president"]`. La taille *stress* est déclarée
`"size": "large"`.

## Difficulté estimée

- `teacher_load_ratio` : séances-enseignant requises / capacité utile des
  enseignants, soit `Σ min(plafond, créneaux disponibles)` sur les jours de
  phase.
- `room_load_ratio` : finales / capacité utile des salles.
- `difficulty_score = max(ratios) + (1 − densité enseignants)`. Étiquettes :
  facile < 0.9 ≤ moyenne < 1.2 ≤ difficile < 1.5 ≤ très difficile.

Cet indicateur est une **estimation a priori**. Les résultats de Greedy
montrent qu'il ne prédit pas tout : `small_tight_01`, étiqueté très difficile,
est résolu à chaque graine, alors que `small_constrained_01`, étiqueté
difficile, échoue 3 fois sur 5.

## Commandes

```bash
python scripts/generate_instances.py                       # suite par défaut (20 instances)
python scripts/generate_instances.py --size large --variant tight --count 3 --seed 7 \
    --output data/generated_tight
```

La génération est reproductible : même taille, variante et graine donnent le
même fichier.
