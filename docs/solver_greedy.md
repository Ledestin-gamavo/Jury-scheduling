# Méthode de référence : Greedy

Construction gloutonne simple et explicable, avec une réparation bornée.
C'est la **référence** à laquelle les méthodes d'optimisation sont comparées.
Code : [src/solvers/greedy/](../src/solvers/greedy/).

## Algorithme

```
contexte ← pré-traitement (disponibilités, binômes admissibles J(s))      [preprocessing]
1. Pré-soutenances, étudiants triés par MRV
     pour chaque binôme (p, e) de J(s), classé par coût estimé :
         si s est admissible et qu'aucune finale n'est possible avec (p, e) : binôme suivant
         placer la pré-soutenance au meilleur créneau faisable ; arrêt au premier succès
     sinon : s en attente
2. Finales, admissibles triés par MRV, avec le binôme de la pré-soutenance (H21)
     meilleur (jour, créneau, salle) faisable ; sinon s est retiré et mis en attente
3. Validation complète (SolutionValidator)
4. Réparation si des étudiants sont en attente (au plus max_repair_iterations tours,
   et jamais au-delà de l'échéance time_limit_seconds) :
     évincer jusqu'à repair_eviction_size étudiants liés (même encadrant,
     puis enseignants partagés), réinsérer attente + évincés par MRV ;
     garder l'état si le nombre d'étudiants en attente n'augmente pas, sinon revenir en arrière
5. Statut : valid | incomplete | invalid | invalid_instance
```

- **MRV** (*Minimum Remaining Values*) : on traite d'abord l'étudiant qui a le
  moins de créneaux candidats, puis le moins de binômes. Les égalités restantes
  sont départagées par l'identifiant, ce qui sert seulement à rendre l'ordre
  déterministe.
- **Faisabilité** : un placement n'est proposé que s'il respecte toutes les
  contraintes H1–H21 dans l'état courant (`ScheduleState`), qui suit
  occupations, plafonds et charges de façon incrémentale.
- **Anticipation** : un binôme n'est retenu en pré-soutenance que si une
  finale reste possible avec lui. Sans cela, la continuité H21 ferait souvent
  échouer l'étape 2.

## Coût estimé (classement des candidats)

Pour ordonner binômes, créneaux et salles, Greedy utilise un coût local qui
reprend les objectifs O1–O5 de façon incrémentale :

| Paramètre | Défaut | Terme |
|---|---|---|
| `weight_new_jury_pair` | 3.0 | binôme jamais utilisé (O5) |
| `weight_teacher_load` | 0.5 | charge cumulée du binôme (O3) |
| `weight_presence_days` | 1.0 | nouveau jour de présence (O1) |
| `weight_idle_slots` | 1.0 | créneau d'attente ajouté (O2) |
| `weight_group_breaks` | 2.0 | rupture de groupe d'encadrant ajoutée (O4) |

Avec `use_candidate_ordering=False`, Greedy devient un *first-fit* pur :
premier candidat faisable dans l'ordre de l'instance.

## Aléa et reproductibilité

L'aléa vient de deux sources : le départage des candidats de coût égal et le
tirage des étudiants évincés. Les deux sont pilotés par `random_seed`. La
méthode est donc **stochastique** et elle est exécutée avec les graines 0 à 4.
À graine et instance identiques, le résultat est identique (testé).

## Paramètres (`GreedyConfig`)

| Paramètre | Défaut | Rôle |
|---|---|---|
| `random_seed` | 0 | graine |
| `time_limit_seconds` | 60.0 | budget mural (la réparation s'arrête à l'échéance) |
| `use_mrv_ordering` | True | ordre MRV |
| `use_candidate_ordering` | True | classement par coût (sinon first-fit) |
| `use_repair` | True | réparation par éviction |
| `max_repair_iterations` | 50 | tours de réparation |
| `repair_eviction_size` | 3 | évincés par étudiant en attente et par tour |

Ces valeurs ont été fixées **avant** la campagne et ne sont pas réglées
instance par instance.

## Résultats observés (instances générées, campagne `results/greedy_generated/`)

- **92 exécutions valides sur 100** (20 instances × 5 graines), toutes en moins
  de 1,1 s, y compris l'instance *stress* de 328 étudiants.
- Échecs sur deux instances **solvables** (le témoin le prouve) :
  `small_constrained_01` (3 graines sur 5) et `medium_tight_01` (5 sur 5).
  Greedy y termine avec un planning incomplet bien avant le budget : la
  réparation s'arrête au bout de 50 tours, pas à cause du temps. Ces cas
  montrent la limite d'une construction sans retour arrière global.
- Les séances placées respectent toujours toutes les contraintes : en cas
  d'échec, seules des séances manquent (`test_greedy_never_returns_a_violation_other_than_missing_sessions`).

## Limites

- Aucun retour arrière global : un choix de binôme précoce peut bloquer un
  étudiant traité plus tard.
- Le coût local ne voit pas l'effet global (par exemple l'étendue de charge O3).
- Sur les instances très tendues, la réparation par éviction aléatoire peut
  boucler sans progrès. On peut alors augmenter `max_repair_iterations` dans
  la limite du budget, mais cela change la référence et doit être fait avant
  la campagne finale.
