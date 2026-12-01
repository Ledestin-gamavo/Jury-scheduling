# Formulation du problème (COP)

Problème d'optimisation sous contraintes : composer les jurys et planifier
pré-soutenances et finales, en respectant les contraintes dures H1–H21 et en
minimisant les cinq critères O1–O5. La numérotation est celle de
[constraints_catalog.md](constraints_catalog.md).

## 1. Données

| Symbole | Sens | Champ JSON |
|---|---|---|
| `S` | étudiants ; `S_F ⊆ S` les admissibles en finale | `students`, `eligible_final` |
| `T` | enseignants | `teachers` |
| `P ⊆ T` | habilités à présider | `eligible_roles ∋ "president"` |
| `E ⊆ T` | habilités à examiner ; `E_δ` ceux qui couvrent le domaine `δ` | `eligible_roles ∋ "examiner"`, `domains` |
| `σ(s)` | encadrant de `s`, rapporteur en finale (aucun rôle exigé) | `supervisor_id` |
| `δ(s)` | domaine de `s` | `domain` |
| `R` | salles (finales seulement) | `rooms` |
| `D_pre`, `D_fin` | jours autorisés par phase, disjoints, `max D_pre < min D_fin` | `predefence_days`, `final_defence_days` |
| `K` | créneaux `0..slots_per_day−1` | `slots_per_day` |
| `a(x, j, c)` | 1 si `x` (étudiant, enseignant ou salle) est disponible au jour `j`, créneau `c` ; absent = 0 | `availability` |
| `cap_t`, `cap_r` | plafonds journaliers | `max_sessions_per_day` |

Phases : `φ ∈ {pre, fin}`, avec `D_φ` les jours de la phase.

## 2. Décisions

Pour chaque étudiant, on choisit un **binôme ordonné** (président, examinateur),
commun aux deux phases, puis un jour et un créneau par phase, et une salle pour
la finale.

Binômes admissibles de `s` (H8–H12 appliquées à la source) :

```
J(s) = {(p, e) ∈ P × E_δ(s) : p ≠ e  et, si s ∈ S_F, p ≠ σ(s) et e ≠ σ(s)}
```

Formulation compacte (variables binaires) :

```
y[s, p, e]        = 1 si (p, e) ∈ J(s) est le jury de s          (une fois pour les deux phases)
x[s, φ, j, c]     = 1 si la séance de phase φ de s a lieu au jour j ∈ D_φ, créneau c
w[s, j, c, r]     = 1 si la finale de s a lieu dans la salle r au jour j, créneau c
```

Avec `y` partagé, la **continuité H21 est structurelle** : il n'y a qu'un seul
jury par étudiant.

## 3. Contraintes dures

Présence d'un enseignant `t` à `(j, c)` : il est président ou examinateur
d'une séance de l'une ou l'autre phase, ou encadrant d'une finale. On note
`u[t, j, c]` cette expression (somme de produits `y · x`, linéarisée par CP-SAT).

```
H1   Σ_{j,c} x[s, pre, j, c] = 1                                  ∀ s ∈ S
H2   Σ_{j,c} x[s, fin, j, c] = 1 si s ∈ S_F, 0 sinon              ∀ s ∈ S
H3   x[s, φ, j, c] = 0 pour j ∉ D_φ                                (domaine des variables)
H4   j ∈ 0..days−1, c ∈ K                                           (domaine des variables)
H5   x[s, φ, j, c] ≤ a(s, j, c)
H6   y[s, p, e] + x[s, φ, j, c] − 1 ≤ a(p, j, c) et ≤ a(e, j, c)
H7   x[s, fin, j, c] ≤ a(σ(s), j, c)
H8–H12   Σ_{(p,e) ∈ J(s)} y[s, p, e] = 1                          ∀ s ∈ S
H13  u[t, j, c] ≤ 1                                                ∀ t, j, c
H14  Σ_φ x[s, φ, j, c] ≤ 1                                         ∀ s, j, c   (redondante)
H15  Σ_s w[s, j, c, r] ≤ 1                                         ∀ r, j, c
H16  aucune variable w pour la pré-soutenance
H17  Σ_r w[s, j, c, r] = x[s, fin, j, c]                           ∀ s ∈ S_F, j, c
H18  w[s, j, c, r] ≤ a(r, j, c)
H19  Σ_c u[t, j, c] ≤ cap_t                                        ∀ t, j
H20  Σ_{s, c} w[s, j, c, r] ≤ cap_r                                ∀ r, j
H21  y commun aux deux phases                                       (structurelle)
```

## 4. Objectifs

Notations : `n[t, j] = Σ_c u[t, j, c]` (séances de `t` au jour `j`),
`L_t = Σ_j n[t, j]` (charge totale).

```
O1  teacher_presence_days   = Σ_{t, j} [n[t, j] ≥ 1]
O2  teacher_idle_slots      = Σ_{t, j : n[t,j] ≥ 1} (dernier[t, j] − premier[t, j] + 1 − n[t, j])
O3  teacher_load_range      = max_{t ∈ T} L_t − min_{t ∈ T} L_t          (tous les enseignants)
O4  supervisor_group_breaks = Σ_{σ, φ} max(0, G[σ, φ] − 1)
O5  distinct_jury_pairs     = |{(p, e) : Σ_s y[s, p, e] ≥ 1}|
```

`G[σ, φ]` compte les groupes d'étudiants de l'encadrant `σ` (définition par
phase dans [metrics_definition.md](metrics_definition.md)).

**Stratégie multi-objectif.** Le contrat n'impose aucune pondération. Le projet
rapporte toujours le **vecteur complet** (O1…O5). Les solveurs qui ont besoin
d'un scalaire utilisent une somme pondérée **explicite et configurable**
(`metrics.evaluate.DEFAULT_WEIGHTS`, poids 1 par défaut). Ce choix est une
convention expérimentale : les unités diffèrent, et les comparaisons entre
méthodes se font critère par critère (rapport de campagne, section 4).

Une valeur calculée par un modèle (par exemple l'objectif CP-SAT) n'est jamais
rapportée comme résultat. Les métriques publiées sont recalculées par le
validateur officiel sur le fichier exporté.

## 5. Représentation utilisée par CP-SAT

Le modèle de `src/solvers/cpsat` utilise une seule famille de booléens qui
fusionne jury, temps et salle :

```
z[s, φ, p, e, r, j, c]     avec r = ∅ pour la pré-soutenance
```

- Une variable n'est créée que si elle respecte déjà H3–H12, H16–H18
  (filtrage statique, `variables.generate_candidates`).
- H1–H2 : `Σ z = 1` par (étudiant, phase requise).
- H21 : pour chaque binôme `(p, e)`, `Σ z[s, pre, p, e, ·] = Σ z[s, fin, p, e, ·]`.
- H13–H15, H19–H20 : sommes bornées par ressource (`constraints.py`).
- O1–O5 : variables auxiliaires de présence, de premier et dernier créneau,
  d'étendue de charge, de début de groupe et d'usage de binôme (`objectives.py`).

**Taille.** Un étudiant admissible engendre de l'ordre de
`|P|·|E_δ|·(|D_pre|·|K| + |D_fin|·|K|·|R|)` variables avant filtrage. Cette
représentation est simple et exacte, mais elle grossit vite : sur les grandes
instances, la construction du modèle peut consommer une part importante du
budget de 60 s. Le budget CP-SAT inclut donc la construction : seul le temps
restant est donné au moteur.

## 6. Hypothèses du programme

- Les identifiants n'ont aucune signification et ne guident aucun choix.
- Aucune règle n'est ajoutée au contrat : préférences d'organisation
  (regroupement, réutilisation des binômes) = objectifs, jamais contraintes.
- Les métriques ne sont calculées que pour des solutions valides.
