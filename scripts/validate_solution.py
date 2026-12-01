"""Valide un fichier de solution avec le validateur officiel et le validateur interne.

Exemple ::

    python scripts/validate_solution.py \\
        data/generated/instances/small_balanced_01.json solution.json

Affiche le verdict des deux validateurs, les erreurs (10 premières) et le
vecteur des cinq critères. Code de sortie : 0 si le validateur officiel
accepte la solution, 1 sinon. Le validateur officiel fait foi ; une
divergence avec le validateur interne est signalée.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from metrics.evaluate import METRIC_NAMES  # noqa: E402
from parsers import load_instance, load_solution  # noqa: E402
from parsers.schema_checker import ParserError  # noqa: E402
from validation import SolutionValidator, official_validate_files  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("instance", type=Path)
    parser.add_argument("solution", type=Path)
    parser.add_argument("--json", action="store_true", help="Affiche le rapport officiel brut.")
    args = parser.parse_args()

    official = official_validate_files(args.instance, args.solution)
    if args.json:
        print(json.dumps(official, ensure_ascii=False, indent=2))
        return 0 if official["valid"] else 1

    try:
        instance = load_instance(args.instance)
        internal_errors = list(
            SolutionValidator()
            .validate(instance, load_solution(args.solution, instance=instance))
            .errors
        )
    except ParserError as exc:
        internal_errors = [f"[PARSE] {exc}"]

    print(
        f"Validateur officiel : {'VALIDE' if official['valid'] else 'INVALIDE'} "
        f"({len(official['errors'])} erreur(s))"
    )
    print(
        f"Validateur interne  : {'VALIDE' if not internal_errors else 'INVALIDE'} "
        f"({len(internal_errors)} erreur(s))"
    )
    if official["valid"] != (not internal_errors):
        print("ATTENTION : les deux validateurs divergent (le validateur officiel fait foi).")
    for error in (official["errors"] or internal_errors)[:10]:
        print("  -", error)
    if official["metrics"]:
        vector = [official["metrics"][name] for name in METRIC_NAMES]
        print("Vecteur [" + ", ".join(METRIC_NAMES) + "] =", vector)
    return 0 if official["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
