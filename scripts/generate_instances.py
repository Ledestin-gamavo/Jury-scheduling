"""Génère une suite d'instances v4.0 solvables et leur manifeste.

Chaque instance est contrôlée avant écriture :

* structure : ``validate_instance`` du validateur officiel et parser du projet ;
* solvabilité : le planning témoin passe ``validate_solution`` officiel.

Sorties (dossier ``--output``, par défaut ``data/generated``) ::

    instances/<instance_id>.json   instance v4.0
    witnesses/<instance_id>.json   planning témoin (preuve de solvabilité)
    manifest.json / manifest.csv   statistiques et difficulté estimée

Exemples ::

    python scripts/generate_instances.py                 # suite par défaut
    python scripts/generate_instances.py --size medium --variant tight --count 3 --seed 7
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from generation import SIZES, VARIANTS, generate_instance  # noqa: E402
from parsers import instance_from_dict  # noqa: E402
from validation import official_validate, official_validate_instance  # noqa: E402

DEFAULT_SUITE: tuple[tuple[str, str, int], ...] = (
    # (taille, variante, nombre d'instances)
    ("demo", "easy", 1),
    ("small", "easy", 1),
    ("small", "balanced", 1),
    ("small", "constrained", 1),
    ("small", "tight", 1),
    ("medium", "balanced", 1),
    ("medium", "constrained", 1),
    ("medium", "tight", 1),
    ("large", "balanced", 1),
    ("large", "constrained", 1),
    ("stress", "balanced", 1),
    ("small", "benchmark", 3),
    ("medium", "benchmark", 3),
    ("large", "benchmark", 3),
)
BASE_SEED = 20261201

MANIFEST_COLUMNS = (
    "instance_id",
    "file",
    "size",
    "variant",
    "seed",
    "students",
    "eligible_final",
    "sessions",
    "teachers",
    "presidents",
    "examiners",
    "rooms",
    "domains",
    "days",
    "slots_per_day",
    "teacher_availability_density",
    "student_availability_density",
    "room_availability_density",
    "teacher_load_ratio",
    "room_load_ratio",
    "difficulty_score",
    "estimated_difficulty",
)


def _write_json(path: Path, payload: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--output", default="data/generated", help="Dossier de sortie.")
    parser.add_argument("--size", choices=sorted(SIZES), help="Taille (sinon suite par défaut).")
    parser.add_argument("--variant", choices=sorted(VARIANTS), default="balanced")
    parser.add_argument("--count", type=int, default=1)
    parser.add_argument("--seed", type=int, default=BASE_SEED, help="Graine de base.")
    args = parser.parse_args()

    suite = ((args.size, args.variant, args.count),) if args.size else DEFAULT_SUITE
    output = Path(args.output)
    manifest = []
    for size, variant, count in suite:
        for index in range(1, count + 1):
            seed = (
                args.seed
                + 1000 * list(SIZES).index(size)
                + 100 * list(VARIANTS).index(variant)
                + index
            )
            generated = generate_instance(size, variant, seed, index=index)
            errors = official_validate_instance(generated.instance)
            instance_from_dict(generated.instance)  # le parser du projet doit l'accepter
            check = official_validate(generated.instance, generated.witness)
            if errors or not check["valid"]:
                print(
                    f"ÉCHEC {generated.stats['instance_id']} : {errors[:3]} {check['errors'][:3]}"
                )
                return 1
            instance_id = generated.stats["instance_id"]
            file = output / "instances" / f"{instance_id}.json"
            _write_json(file, generated.instance)
            _write_json(output / "witnesses" / f"{instance_id}.json", generated.witness)
            row = {**generated.stats, "file": file.as_posix()}
            manifest.append(row)
            print(
                f"{instance_id:<26} {row['students']:>4} étudiants  "
                f"{row['teachers']:>4} enseignants  "
                f"{row['rooms']:>2} salles  {row['days']:>2} j x {row['slots_per_day']} cr  "
                f"dispo={row['teacher_availability_density']:.2f}  {row['estimated_difficulty']}"
            )

    _write_json(
        output / "manifest.json",
        {
            "schema_version": "4.0",
            "synthetic": True,
            "generator": "src/generation",
            "count": len(manifest),
            "instances": manifest,
        },
    )
    with (output / "manifest.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=MANIFEST_COLUMNS, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(manifest)
    print(f"{len(manifest)} instances valides et solvables écrites dans {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
