# Définition des métriques

Cinq critères, tous **à minimiser**, calculés **uniquement pour une solution
valide**, et toujours présentés dans cet ordre (vecteur O1…O5). Le calcul de
référence est `compute_metrics` dans
[references/validator.py](../references/validator.py). L'implémentation du
projet (`src/metrics`) est testée contre lui
([tests/test_official_agreement.py](../tests/test_official_agreement.py)).

**Enseignants présents dans une séance** : président et examinateur dans les
deux phases, plus l'encadrant (rapporteur) en finale. Une personne qui cumule
deux rôles ne compte qu'une fois.

## O1 — `teacher_presence_days`

Nombre de couples (enseignant, jour) où l'enseignant assiste à au moins une
séance, en ligne ou en salle.

- Plusieurs séances le même jour comptent une fois par enseignant.
- Exemple : 3 enseignants mobilisés le jour 0 et 2 le jour 5 donnent 5.

## O2 — `teacher_idle_slots`

Pour chaque enseignant et chaque jour où il est présent :
`dernier créneau − premier créneau + 1 − nombre de séances`.

- Une seule séance dans la journée donne 0. Les nuits ne comptent pas.
- Exemple : des séances aux créneaux 1 et 4 donnent `4 − 1 + 1 − 2 = 2`
  (créneaux 2 et 3 en attente).

## O3 — `teacher_load_range`

`max − min` du nombre de séances suivies, sur **tous** les enseignants de
l'instance, y compris ceux qui ne sont jamais utilisés. Le min vaut donc souvent 0.
Les charges individuelles (`teacher_session_counts`) sont rapportées avec la
métrique (colonne du journal de campagne).

## O4 — `supervisor_group_breaks`

Mesure l'éparpillement des étudiants d'un même encadrant. Les groupes sont
définis par phase :

- **Pré-soutenance (en ligne).** Pour chaque (encadrant, jour), on prend les
  créneaux **distincts** occupés par ses étudiants. Un groupe est une suite
  maximale de créneaux consécutifs. Les passages simultanés comptent pour un
  seul créneau, et les séances des autres encadrants n'interrompent rien.
  Exemple : créneaux 1, 1, 2, 4 → groupes {1, 2} et {4}.
- **Finale (en salle).** Pour chaque (jour, salle), on trie les séances par
  (créneau, `student_id`). Un groupe est une suite de séances adjacentes
  (créneaux `c`, `c+1`, …) du même encadrant. Un changement d'encadrant, de
  salle ou de jour, ou un créneau vide, ouvre un nouveau groupe.

Pour chaque (encadrant, phase), on totalise les groupes de tous les jours (et
de toutes les salles en finale), puis on additionne `max(0, total − 1)`. Ce
critère n'exige pas la présence de l'encadrant en pré-soutenance.

## O5 — `distinct_jury_pairs`

Nombre de couples ordonnés distincts (président, examinateur), comptés sur les
pré-soutenances. Réutiliser un binôme ne le compte qu'une fois, et (A, B) ≠ (B, A).
La réutilisation est un objectif souple. La continuité d'un même étudiant
entre ses deux phases est, elle, une contrainte dure (H21).

## Agrégation

Le contrat n'impose aucune pondération. Le projet :

1. rapporte toujours le vecteur complet ;
2. compare les méthodes **critère par critère** (médiane et étendue sur les
   graines ; améliorations, égalités et dégradations par instance) ;
3. utilise, quand un solveur a besoin d'un scalaire, une somme pondérée
   explicite (`DEFAULT_WEIGHTS`, poids 1), présentée comme une convention
   expérimentale et non comme un objectif institutionnel.

`EvaluationResult.dominates` fournit la dominance de Pareto entre deux
vecteurs, pour l'analyse des compromis.
