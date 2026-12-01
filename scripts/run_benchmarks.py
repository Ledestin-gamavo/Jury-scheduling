"""Campagne reproductible conforme au protocole du sujet.

Exemples ::

    # Greedy sur toutes les instances d'un manifeste, graines 0..4, budget 60 s
    python scripts/run_benchmarks.py --manifest data/generated/manifest.json --methods greedy

    # Fichiers explicites, plusieurs méthodes
    python scripts/run_benchmarks.py data/generated/instances/small_*.json \\
        --methods greedy local_search

Sorties (``--output``) : ``runs.jsonl``, ``runs.csv``, ``environment.json``,
``report.md``, ``solutions/<méthode>/`` et ``validation/<méthode>/``.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from benchmarking import METHODS, CampaignConfig, run_campaign, write_campaign_report  # noqa: E402


def _manifest_files(manifest: Path) -> list[Path]:
    """Fichiers d'un manifeste ; chemins relatifs au dossier courant ou au manifeste."""
    data = json.loads(manifest.read_text(encoding="utf-8"))
    files = []
    for item in data["instances"]:
        candidate = Path(item["file"])
        if not candidate.exists():
            candidate = manifest.parent / Path(item["file"]).name
        files.append(candidate)
    return files


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("instances", nargs="*", help="Fichiers d'instance v4.0.")
    parser.add_argument("--manifest", type=Path, help="Manifeste listant les instances.")
    parser.add_argument("--methods", nargs="+", default=["greedy"], choices=sorted(METHODS))
    parser.add_argument("--seeds", nargs="+", type=int, default=[0, 1, 2, 3, 4])
    parser.add_argument(
        "--budget", type=float, default=60.0, help="Budget mural par exécution (s)."
    )
    parser.add_argument("--threads", type=int, default=1)
    parser.add_argument("--output", default="results/campaign")
    args = parser.parse_args()

    files = [Path(p) for p in args.instances]
    if args.manifest:
        files += _manifest_files(args.manifest)
    missing = [str(f) for f in files if not f.exists()]
    if not files or missing:
        parser.error(f"aucune instance ou fichiers absents : {missing[:5]}")

    config = CampaignConfig(
        methods=tuple(args.methods),
        seeds=tuple(args.seeds),
        budget_seconds=args.budget,
        threads=args.threads,
        output_dir=args.output,
    )

    def progress(row: dict) -> None:
        metrics = (
            ""
            if not row.get("valid")
            else (
                f"[{row['teacher_presence_days']}, {row['teacher_idle_slots']}, "
                f"{row['teacher_load_range']}, {row['supervisor_group_breaks']}, "
                f"{row['distinct_jury_pairs']}]"
            )
        )
        print(
            f"{row['instance_id']:<24} {row['method']:<13} seed={row['seed']}  "
            f"{row.get('stop_status', '?'):<20} "
            f"{row.get('solve_seconds', 0) or 0:>8.3f} s  {metrics}",
            flush=True,
        )

    rows = run_campaign(files, config, progress=progress)
    report = write_campaign_report(rows, Path(args.output) / "report.md", reference="greedy")
    valid = sum(bool(r.get("valid")) for r in rows)
    print(f"\n{valid}/{len(rows)} exécutions valides. Rapport : {report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
