"""Outils pour la plateforme https://ratheil.info/outils/soutenances/.

La plateforme est un visualiseur **local** (JavaScript, aucun envoi de
données) qui lit le format 3.0. Sous-commandes ::

    fetch    télécharge la page dans tools/visualiseur/visualiseur.html
    convert  écrit les copies 3.0 d'une instance et de solutions dans tools/visualiseur/imports/
    check    compare verdict et scores de la plateforme (via Node) au validateur officiel
    pack     prépare tout un dossier de campagne pour la plateforme (instances, solutions
             par solveur, index des verdicts) dans data/platform/
    serve    sert tools/visualiseur/ en local (http://127.0.0.1:8765/visualiseur.html)

Exemple ::

    python scripts/visualizer.py fetch
    python scripts/visualizer.py convert data/generated/instances/small_balanced_01.json \\
        results/campaign/solutions/greedy/small_balanced_01__greedy__seed0.json
    python scripts/visualizer.py check  data/generated/instances/small_balanced_01.json \\
        results/campaign/solutions/greedy/*.json
    python scripts/visualizer.py pack results/official_seed0
    python scripts/visualizer.py serve
"""

from __future__ import annotations

import argparse
import functools
import http.server
import json
import shutil
import subprocess
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from exporters import export_for_visualizer, to_visualizer_instance, to_visualizer_solution  # noqa: E402
from validation import official_validate_files  # noqa: E402

PLATFORM_URL = "https://ratheil.info/outils/soutenances/"
TOOL_DIR = ROOT / "tools" / "visualiseur"
PAGE = TOOL_DIR / "visualiseur.html"
ENGINE = ROOT / "scripts" / "visualizer_engine.cjs"
INSTANCES_V4 = ROOT / "data" / "processed" / "instances_v4"
METRICS = (
    "teacher_presence_days",
    "teacher_idle_slots",
    "teacher_load_range",
    "supervisor_group_breaks",
    "distinct_jury_pairs",
)


def fetch() -> int:
    TOOL_DIR.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(PLATFORM_URL, timeout=30) as response:  # noqa: S310 - URL fixe
        PAGE.write_bytes(response.read())
    print(f"Page enregistrée : {PAGE} ({PAGE.stat().st_size} octets)")
    return 0


def convert(instance: Path, solutions: list[Path]) -> int:
    out = TOOL_DIR / "imports"
    for path in export_for_visualizer(instance, None, out):
        print(path)
    for solution in solutions:
        print(export_for_visualizer(instance, solution, out)[1])
    return 0


def _platform_verdict(instance_v3: Path, solution_v3: Path) -> dict:
    """Verdict et métriques calculés par le moteur JavaScript de la page (Node)."""
    run = subprocess.run(
        ["node", str(ENGINE), str(PAGE), str(instance_v3), str(solution_v3)],
        capture_output=True,
        text=True,
        encoding="utf-8",
        check=False,
    )
    if run.returncode != 0:
        raise RuntimeError(f"erreur Node : {run.stderr[:300]}")
    return json.loads(run.stdout)


def _vector(metrics: dict | None) -> list | None:
    return [metrics[m] for m in METRICS] if metrics else None


def _platform_ready() -> bool:
    if not PAGE.exists():
        fetch()
    return shutil.which("node") is not None


def pack(campaign: Path, output: Path, instances_dir: Path | None = None) -> int:
    """Convertit en 3.0 les instances et solutions d'une campagne, rangées par solveur.

    Écrit ``instances/<id>.json``, ``solutions/<méthode>/<id>__<méthode>__seed<g>.json``
    et ``INDEX.md`` (verdict officiel, verdict plateforme, vecteur O1–O5, temps).
    Toutes les instances de ``instances_dir`` sont converties, même sans solution.
    """
    rows = [
        json.loads(line)
        for line in (campaign / "runs.jsonl").read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    node = _platform_ready()
    (output / "instances").mkdir(parents=True, exist_ok=True)
    done: set[str] = set()
    for path in sorted((instances_dir or INSTANCES_V4).glob("*.json")):
        raw = json.loads(path.read_text(encoding="utf-8"))
        if "instance_id" not in raw:
            continue  # manifest.json
        (output / "instances" / f"{raw['instance_id']}.json").write_text(
            json.dumps(to_visualizer_instance(raw), ensure_ascii=False), encoding="utf-8"
        )
        done.add(raw["instance_id"])
    table: list[list[str]] = []
    disagreements = 0
    for row in rows:
        instance_path = Path(row["instance_file"])
        instance_v3 = output / "instances" / f"{row['instance_id']}.json"
        if row["instance_id"] not in done:
            raw = json.loads(instance_path.read_text(encoding="utf-8"))
            instance_v3.write_text(
                json.dumps(to_visualizer_instance(raw), ensure_ascii=False), encoding="utf-8"
            )
            done.add(row["instance_id"])
        solution_path = Path(row.get("solution_file") or "")
        if not row.get("solution_file") or not solution_path.exists():
            table.append([row["instance_id"], row["method"], "erreur", "—", "—", "—"])
            continue
        target = output / "solutions" / row["method"] / solution_path.name
        target.parent.mkdir(parents=True, exist_ok=True)
        raw = json.loads(solution_path.read_text(encoding="utf-8"))
        target.write_text(
            json.dumps(to_visualizer_solution(raw), ensure_ascii=False), encoding="utf-8"
        )
        official = official_validate_files(instance_path, solution_path)
        platform = "non vérifié (Node absent)"
        if node:
            verdict = _platform_verdict(instance_v3, target)
            same = verdict.get("valid") == official["valid"] and _vector(
                verdict.get("metrics")
            ) == _vector(official["metrics"])
            disagreements += not same
            platform = ("valide" if verdict.get("valid") else "invalide") + (
                "" if same else " (DIVERGENCE)"
            )
        vec = _vector(official["metrics"]) if official["valid"] else None
        table.append(
            [
                row["instance_id"],
                row["method"],
                "valide" if official["valid"] else f"invalide ({len(official['errors'])} erreurs)",
                platform,
                " · ".join(map(str, vec)) if vec else "—",
                f"{row.get('solve_seconds') or 0:.1f} s",
            ]
        )
    lines = [
        "# Fichiers pour la plateforme",
        "",
        f"Campagne source : `{campaign.as_posix()}`. Fichiers au format 3.0 lu par la "
        "plateforme ; les fichiers 4.0 de la campagne restent la référence.",
        "",
        "**Importer uniquement les fichiers de ce dossier** (format 3.0). Les fichiers de "
        "`data/processed/instances_v4/` et `results/` sont en 4.0 : la page les refuse.",
        "",
        "Importer d'abord `instances/<id>.json`, puis "
        "`solutions/<solveur>/<id>__<solveur>__seed0.json`.",
        "",
        "Vecteur O1 · O2 · O3 · O4 · O5 = présence · attente · écart de charge · "
        "ruptures encadrant · binômes (à minimiser).",
        "",
        "| instance | solveur | validateur officiel | plateforme "
        "| O1 · O2 · O3 · O4 · O5 | temps |",
        "|---|---|---|---|---|---|",
    ]
    lines += ["| " + " | ".join(r) + " |" for r in table]
    (output / "INDEX.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(done)} instances et {len(table)} solutions écrites dans {output}")
    print(f"Index : {output / 'INDEX.md'}")
    if node:
        print(f"Accord plateforme / officiel : {len(table) - disagreements}/{len(table)}")
    return 1 if disagreements else 0


def check(instance: Path, solutions: list[Path]) -> int:
    """Exécute le moteur de la page et le validateur officiel sur chaque solution."""
    if not PAGE.exists():
        print("Page absente : lancer d'abord `python scripts/visualizer.py fetch`.")
        return 2
    if shutil.which("node") is None:
        print("Node.js introuvable : la comparaison automatique est impossible.")
        return 2
    tmp = TOOL_DIR / "tmp"
    tmp.mkdir(parents=True, exist_ok=True)
    inst_v3 = tmp / "instance.json"
    inst_v3.write_text(
        json.dumps(to_visualizer_instance(json.loads(instance.read_text(encoding="utf-8")))),
        encoding="utf-8",
    )
    disagreements = 0
    for solution in solutions:
        sol_v3 = tmp / "solution.json"
        sol_v3.write_text(
            json.dumps(to_visualizer_solution(json.loads(solution.read_text(encoding="utf-8")))),
            encoding="utf-8",
        )
        try:
            platform = _platform_verdict(inst_v3, sol_v3)
        except RuntimeError as exc:
            print(f"{solution.name}: {exc}")
            disagreements += 1
            continue
        official = official_validate_files(instance, solution)
        p_vec = _vector(platform.get("metrics"))
        o_vec = _vector(official["metrics"])
        same = platform.get("valid") == official["valid"] and p_vec == o_vec
        disagreements += not same
        print(
            f"{solution.name:<48} "
            f"plateforme: {'valide' if platform.get('valid') else 'INVALIDE'} {p_vec}  "
            f"officiel: {'valide' if official['valid'] else 'INVALIDE'} {o_vec}  "
            f"{'OK' if same else 'DIVERGENCE'}"
        )
        if not same:
            print(
                "   plateforme:",
                (
                    platform.get("structural_instance")
                    or platform.get("structural_solution")
                    or platform.get("errors")
                )[:3],
            )
            print("   officiel  :", official["errors"][:3])
    return 1 if disagreements else 0


def serve(port: int) -> int:
    if not PAGE.exists():
        fetch()
    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(TOOL_DIR))
    with http.server.ThreadingHTTPServer(("127.0.0.1", port), handler) as server:
        print(f"Plateforme servie sur http://127.0.0.1:{port}/visualiseur.html")
        print(f"Fichiers à importer : {TOOL_DIR / 'imports'} (Ctrl+C pour arrêter)")
        server.serve_forever()
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("fetch")
    for name in ("convert", "check"):
        p = sub.add_parser(name)
        p.add_argument("instance", type=Path)
        p.add_argument("solutions", type=Path, nargs="*")
    p = sub.add_parser("pack")
    p.add_argument("campaign", type=Path, help="Dossier de campagne (contient runs.jsonl).")
    p.add_argument("--output", type=Path, default=ROOT / "data" / "platform")
    p.add_argument("--instances", type=Path, default=INSTANCES_V4, help="Instances 4.0.")
    p = sub.add_parser("serve")
    p.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    if args.command == "fetch":
        return fetch()
    if args.command == "convert":
        return convert(args.instance, args.solutions)
    if args.command == "check":
        return check(args.instance, args.solutions)
    if args.command == "pack":
        return pack(args.campaign, args.output, args.instances)
    return serve(args.port)


if __name__ == "__main__":
    raise SystemExit(main())
