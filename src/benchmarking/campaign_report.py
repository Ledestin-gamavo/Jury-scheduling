"""Synthèse Markdown d'une campagne (section 5 du sujet).

Tableaux produits :

1. **Faisabilité** par méthode et taille : exécutions, exécutions valides,
   taux, instances avec au moins une solution valide.
2. **Qualité et temps** par méthode et taille : médiane et étendue
   ``[min – max]`` du temps de résolution et des cinq critères, sur les
   exécutions valides uniquement.
3. **Détail par instance** : statuts et vecteur médian.
4. **Comparaison à la référence** (si plusieurs méthodes) : sur les instances
   où les deux méthodes ont une solution valide, nombre d'instances où chaque
   critère médian s'améliore, se dégrade ou reste égal.

Aucune pénalité d'échec n'est mélangée aux métriques : une exécution non
valide compte dans le taux de validité et nulle part ailleurs.
"""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from statistics import median
from typing import Any, Iterable

from metrics.evaluate import METRIC_NAMES

__all__ = ["campaign_markdown", "write_campaign_report"]

_SHORT = {
    "teacher_presence_days": "présence",
    "teacher_idle_slots": "attente",
    "teacher_load_range": "écart charge",
    "supervisor_group_breaks": "ruptures enc.",
    "distinct_jury_pairs": "binômes",
}
_SIZE_ORDER = ("demo", "small", "medium", "large", "stress")


def _num(value: Any) -> float | None:
    if value in (None, ""):
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _is_valid(row: dict[str, Any]) -> bool:
    return str(row.get("valid")).lower() == "true"


def _fmt(values: list[float], digits: int = 1) -> str:
    if not values:
        return "—"
    med, low, high = median(values), min(values), max(values)

    def f(x: float) -> str:
        return f"{x:.{digits}f}" if digits else f"{x:g}"

    return f(med) if low == high else f"{f(med)} [{f(low)}–{f(high)}]"


def _table(header: list[str], rows: list[list[str]]) -> list[str]:
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    lines += ["| " + " | ".join(r) + " |" for r in rows]
    return lines


def _size_key(size: str) -> tuple[int, str]:
    return (_SIZE_ORDER.index(size) if size in _SIZE_ORDER else len(_SIZE_ORDER), size)


def campaign_markdown(rows: Iterable[dict[str, Any]], reference: str = "greedy") -> str:
    """Construit le rapport Markdown à partir des lignes de journal."""
    rows = list(rows)
    methods = list(dict.fromkeys(r["method"] for r in rows))
    groups: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    by_instance: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for r in rows:
        groups[(r["method"], r["size_group"])].append(r)
        by_instance[(r["method"], r["instance_id"])].append(r)
    keys = sorted(groups, key=lambda k: (methods.index(k[0]), _size_key(k[1])))

    out = [
        "# Rapport de campagne",
        "",
        f"Exécutions : {len(rows)} · méthodes : {', '.join(methods)} · "
        f"instances : {len({r['instance_id'] for r in rows})}.",
        "Les métriques viennent du validateur officiel appliqué au fichier exporté ; "
        "elles ne portent que sur les exécutions valides dans le budget.",
        "",
        "## 1. Faisabilité",
        "",
    ]
    feas = []
    for method, size in keys:
        g = groups[(method, size)]
        valid = [r for r in g if _is_valid(r)]
        inst = {r["instance_id"] for r in g}
        inst_ok = {r["instance_id"] for r in valid}
        feas.append(
            [
                method,
                size,
                str(len(g)),
                str(len(valid)),
                f"{len(valid) / len(g):.0%}",
                f"{len(inst_ok)}/{len(inst)}",
            ]
        )
    out += _table(
        ["méthode", "taille", "exécutions", "valides", "taux", "instances ≥1 valide"], feas
    )

    out += ["", "## 2. Temps et qualité (médiane [min–max], exécutions valides)", ""]
    qual = []
    for method, size in keys:
        valid = [r for r in groups[(method, size)] if _is_valid(r)]
        line = [
            method,
            size,
            str(len(valid)),
            _fmt(
                [
                    _num(r["solve_seconds"])
                    for r in valid
                    if _num(r.get("solve_seconds")) is not None
                ],
                3,
            ),
        ]
        line += [_fmt([_num(r[m]) for r in valid], 0) for m in METRIC_NAMES]
        qual.append(line)
    out += _table(
        ["méthode", "taille", "valides", "temps (s)"] + [_SHORT[m] for m in METRIC_NAMES], qual
    )

    out += ["", "## 3. Détail par instance", ""]
    detail = []
    for (method, instance_id), g in sorted(
        by_instance.items(),
        key=lambda kv: (methods.index(kv[0][0]), _size_key(kv[1][0]["size_group"]), kv[0][1]),
    ):
        valid = [r for r in g if _is_valid(r)]
        statuses = ", ".join(sorted({str(r.get("stop_status")) for r in g}))
        line = [
            method,
            instance_id,
            f"{len(valid)}/{len(g)}",
            statuses,
            _fmt(
                [_num(r["solve_seconds"]) for r in g if _num(r.get("solve_seconds")) is not None], 3
            ),
        ]
        line += [_fmt([_num(r[m]) for r in valid], 0) for m in METRIC_NAMES]
        detail.append(line)
    out += _table(
        ["méthode", "instance", "valides", "statuts", "temps (s)"]
        + [_SHORT[m] for m in METRIC_NAMES],
        detail,
    )

    others = [m for m in methods if m != reference]
    if reference in methods and others:
        out += [
            "",
            f"## 4. Comparaison à la référence `{reference}`",
            "",
            "Par instance, médiane des exécutions valides de chaque méthode. "
            "Format : améliorations / égalités / dégradations.",
            "",
        ]
        comp = []
        for method in others:
            common = [
                i
                for (m, i) in by_instance
                if m == method
                and any(_is_valid(r) for r in by_instance[(method, i)])
                and any(_is_valid(r) for r in by_instance.get((reference, i), []))
            ]
            line = [method, str(len(common))]
            for metric in METRIC_NAMES:
                better = equal = worse = 0
                for i in common:
                    a = median(_num(r[metric]) for r in by_instance[(method, i)] if _is_valid(r))
                    b = median(_num(r[metric]) for r in by_instance[(reference, i)] if _is_valid(r))
                    better += a < b
                    equal += a == b
                    worse += a > b
                line.append(f"{better}/{equal}/{worse}")
            comp.append(line)
        out += _table(["méthode", "instances communes"] + [_SHORT[m] for m in METRIC_NAMES], comp)

    failures = [r for r in rows if not _is_valid(r)]
    out += ["", "## 5. Exécutions non valides", ""]
    if failures:
        out += _table(
            ["méthode", "instance", "graine", "statut", "solveur", "erreur"],
            [
                [
                    r["method"],
                    r["instance_id"],
                    str(r["seed"]),
                    str(r.get("stop_status")),
                    str(r.get("solver_status", "")),
                    str(r.get("error", ""))[:80],
                ]
                for r in failures
            ],
        )
    else:
        out.append("Aucune.")
    return "\n".join(out) + "\n"


def write_campaign_report(
    rows: Iterable[dict[str, Any]], destination: str | Path, reference: str = "greedy"
) -> Path:
    """Écrit le rapport Markdown et retourne son chemin."""
    path = Path(destination)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(campaign_markdown(rows, reference), encoding="utf-8")
    return path
