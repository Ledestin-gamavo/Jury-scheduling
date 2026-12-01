"""Régénère le rapport Markdown d'une campagne à partir de son journal.

Exemple ::

    python scripts/generate_report.py results/greedy_generated
    python scripts/generate_report.py results/a results/b --output reports/comparaison.md

Lit ``runs.jsonl`` dans chaque dossier (plusieurs dossiers = campagnes
fusionnées, par exemple une campagne par méthode) et écrit le rapport
(par défaut ``<premier dossier>/report.md``).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from benchmarking import write_campaign_report  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("campaigns", type=Path, nargs="+", help="Dossiers contenant runs.jsonl.")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--reference", default="greedy", help="Méthode de référence.")
    args = parser.parse_args()

    rows = []
    for folder in args.campaigns:
        journal = folder / "runs.jsonl"
        if not journal.exists():
            parser.error(f"journal absent : {journal}")
        rows += [
            json.loads(line) for line in journal.read_text(encoding="utf-8").splitlines() if line
        ]
    output = args.output or args.campaigns[0] / "report.md"
    print(write_campaign_report(rows, output, reference=args.reference))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
