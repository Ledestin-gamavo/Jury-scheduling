"""Campagne finale : toutes les méthodes sur toutes les instances d'un manifeste.

Raccourci de ``run_benchmarks.py`` avec les paramètres figés du protocole
(graines 0–4, budget 60 s, 1 thread, méthodes greedy, local_search, annealing, cpsat et hybrid).

Prérequis : instances migrées par
``python scripts/migrate_instances.py data/raw/instances_originales data/processed/instances_v4``.

Exemple ::

    python scripts/benchmark_all.py                                  # 30 instances officielles
    python scripts/benchmark_all.py --manifest data/generated/manifest.json \\
        --output results/generated_all
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import run_benchmarks  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--manifest", default="data/processed/instances_v4/manifest.json")
    parser.add_argument("--output", default="results/official_all")
    args = parser.parse_args()
    sys.argv = [
        "run_benchmarks.py",
        "--manifest",
        args.manifest,
        "--methods",
        "greedy",
        "local_search",
        "annealing",
        "cpsat",
        "hybrid",
        "--seeds",
        "0",
        "1",
        "2",
        "3",
        "4",
        "--budget",
        "60",
        "--threads",
        "1",
        "--output",
        args.output,
    ]
    return run_benchmarks.main()


if __name__ == "__main__":
    raise SystemExit(main())
