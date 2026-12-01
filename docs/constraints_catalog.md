# Catalogue des contraintes

Ce document est la **référence de numérotation** du projet. Les mêmes codes
(H0–H21 pour les contraintes dures, O1–O5 pour les objectifs) sont utilisés
dans [cop_formulation.md](cop_formulation.md), dans le code et dans les tests.

Source des règles : le contrat [references/schema_contract.md](../references/schema_contract.md)
(v4.0) et le sujet. En cas de doute, le validateur officiel
[references/validator.py](../references/validator.py) fait foi.

## Contraintes dures

Une solution qui viole une seule de ces règles est **invalide** ; aucun gain
sur un objectif ne compense une violation.

Légende des colonnes :
- **Validateur** : code d'erreur émis par `src/validation` ;
- **CP-SAT** : traduction dans `src/solvers/cpsat` (*filtre* = la variable
  n'est pas créée) ;
- **Test** : fonction de [tests/test_constraint_cases.py](../tests/test_constraint_cases.py)
  qui introduit la violation et vérifie le rejet par les deux validateurs.

| Code | Règle | Validateur | CP-SAT | Test |
|---|---|---|---|---|
| H0 | Format JSON strict et références existantes (schéma v4.0, entiers sans décimale, pas de clé inconnue ni dupliquée) | parser (`SchemaError`), `REF_*`, `HEADER` | données lues | `test_parser.py` |
| H1 | Exactement une pré-soutenance par étudiant | `COVERAGE` | `Σ = 1` | `duplicated_predefence` |
| H2 | Une finale si et seulement si `eligible_final` | `COVERAGE` | `Σ = 1` / aucune variable | `final_for_ineligible_student` |
| H3 | Pré-soutenance un jour de `predefence_days`, finale un jour de `final_defence_days` | `PERIOD` | filtre | `predefence_on_final_day` |
| H4 | Jour et créneau dans l'horizon ; une séance occupe exactement un créneau | `TIME_BOUNDS` | par construction | `slot_outside_horizon` |
| H5 | Étudiant disponible à son créneau (deux phases) | `AVAIL_STUDENT` | filtre | `student_unavailable` |
| H6 | Président et examinateur disponibles (deux phases) | `AVAIL_TEACHER` | filtre | `teacher_unavailable` |
| H7 | Encadrant (rapporteur) disponible à la finale | `AVAIL_TEACHER` | filtre | `supervisor_unavailable_at_final` |
| H8 | Président habilité (`president` ∈ `eligible_roles`) | `ROLE_PRESIDENT` | filtre | `president_without_role` |
| H9 | Examinateur habilité (`examiner` ∈ `eligible_roles`) | `ROLE_EXAMINER` | filtre | `examiner_without_role` |
| H10 | L'examinateur couvre le domaine de l'étudiant (pas d'exigence pour le président) | `ROLE_DOMAIN` | filtre | `examiner_wrong_domain` |
| H11 | Président ≠ examinateur | `ROLE_DISTINCT` | filtre | `same_president_and_examiner` |
| H12 | En finale, président, examinateur et encadrant tous distincts | `ROLE_DISTINCT` | filtre | `supervisor_presides_final` |
| H13 | Un enseignant présent n'est jamais dans deux séances simultanées (l'encadrant compte en finale seulement) | `OVERLAP_TEACHER` | `Σ ≤ 1` par (t, j, c) | `teacher_overlap` |
| H14 | Un étudiant n'est jamais dans deux séances simultanées | `OVERLAP_STUDENT` | `Σ ≤ 1` par (e, j, c) | `student_overlap` |
| H15 | Une salle accueille au plus une finale par créneau | `OVERLAP_ROOM` | `Σ ≤ 1` par (r, j, c) | `room_overlap` |
| H16 | Pré-soutenance en ligne : `room_id = null` | `ROOM_FORBIDDEN` (+ schéma) | par construction | `room_on_predefence` |
| H17 | Finale en salle : `room_id` d'une salle existante | `ROOM_REQUIRED`, `ROOM_UNKNOWN` (+ schéma) | par construction | `final_without_room` |
| H18 | Salle disponible au créneau de la finale | `AVAIL_ROOM` | filtre | `room_unavailable` |
| H19 | Plafond journalier de chaque enseignant, toutes phases confondues | `CAPACITY_TEACHER` | `Σ ≤ cap_t` par (t, j) | `teacher_daily_cap` |
| H20 | Plafond journalier de chaque salle (finales seulement) | `CAPACITY_ROOM` | `Σ ≤ cap_r` par (r, j) | `room_daily_cap` |
| H21 | Continuité : même président **et** même examinateur, dans les mêmes rôles, entre les deux phases | `CONTINUITY_PRESIDENT`, `CONTINUITY_EXAMINER` | égalité par binôme | `continuity_roles_swapped` |

Remarques :

- **H14 est redondante** avec H1 à H3 : les périodes sont disjointes et chaque
  étudiant a au plus une séance par phase. Elle reste contrôlée par sécurité.
- **H16 et H17** sont déjà imposées par le schéma JSON : un fichier qui les
  viole est refusé dès la lecture. Le validateur les contrôle aussi pour les
  objets construits en mémoire (`test_room_rules_on_in_memory_sessions`).
- Les pré-soutenances n'ont **aucune** contrainte de salle (ni disponibilité,
  ni simultanéité, ni plafond).
- L'encadrant n'a besoin d'aucun rôle ni domaine. En pré-soutenance, il n'est
  présent que s'il est choisi comme président ou examinateur, ce qui est
  autorisé pour un étudiant non admissible et interdit (H12 via H21) pour un
  étudiant admissible.

## Objectifs (contraintes souples)

Les cinq critères sont calculés par le validateur officiel, pour les solutions
valides uniquement. Tous sont à minimiser et sont toujours présentés dans cet
ordre. Définitions exactes : [metrics_definition.md](metrics_definition.md).

| Code | Critère | Unité |
|---|---|---|
| O1 | `teacher_presence_days` | enseignant × jour |
| O2 | `teacher_idle_slots` | créneaux |
| O3 | `teacher_load_range` | séances |
| O4 | `supervisor_group_breaks` | groupes supplémentaires |
| O5 | `distinct_jury_pairs` | binômes ordonnés |

## Vérification

- `tests/test_constraint_cases.py` : un cas de violation par contrainte (H1–H21),
  rejeté par le validateur interne **et** par le validateur officiel.
- `tests/test_official_agreement.py` : sur des instances générées, le
  validateur interne et l'évaluateur de métriques donnent le même verdict et
  le même vecteur que le validateur officiel.
