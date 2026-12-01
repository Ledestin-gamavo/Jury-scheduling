"""Migre des instances 3.0 (ou 4.0) vers le contrat 4.0 et les valide.

Exemple ::

    python scripts/migrate_instances.py data/raw/instances_originales data/processed/instances_v4

Chaque fichier migré doit passer ``validate_instance`` du validateur officiel ;
sinon il n'est pas écrit et le script se termine avec le code 1.

Si un ``manifest.json`` accompagne la source (dans le dossier ou son parent),
une copie est écrite dans la destination avec les chemins des fichiers migrés :
``run_benchmarks.py --manifest data/processed/instances_v4/manifest.json``.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from preprocessing.instance_migrator import migrate_instance  # noqa: E402
from validation import official_validate_instance  # noqa: E402


def _write_manifest(source: Path, destination: Path) -> None:
    """Recopie le manifeste source en pointant vers les fichiers migrés."""
    folder = source if source.is_dir() else source.parent
    found = [m for m in (folder / "manifest.json", folder.parent / "manifest.json") if m.exists()]
    if not found:
        return
    manifest = json.loads(found[0].read_text(encoding="utf-8"))
    kept = []
    for item in manifest.get("instances", []):
        target = destination / Path(item["file"]).name
        if target.exists():
            kept.append({**item, "file": target.as_posix()})
    manifest["instances"] = kept
    manifest["count"] = len(kept)
    (destination / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
    )
    print(f"Manifeste : {destination / 'manifest.json'} ({len(kept)} instances)")


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("source", type=Path, help="Dossier (ou fichier) d'instances à migrer.")
    parser.add_argument("destination", type=Path, help="Dossier de sortie.")
    args = parser.parse_args()

    files = sorted(args.source.glob("*.json")) if args.source.is_dir() else [args.source]
    if not files:
        parser.error(f"aucune instance JSON dans {args.source}")
    args.destination.mkdir(parents=True, exist_ok=True)
    failures = 0
    for file in files:
        try:
            migrated = migrate_instance(json.loads(file.read_text(encoding="utf-8")))
        except (ValueError, json.JSONDecodeError) as exc:
            print(f"ÉCHEC {file.name} : {exc}")
            failures += 1
            continue
        errors = official_validate_instance(migrated)
        if errors:
            print(f"ÉCHEC {file.name} : {errors[:3]}")
            failures += 1
            continue
        (args.destination / file.name).write_text(
            json.dumps(migrated, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
        )
        print(f"OK    {file.name}")
    _write_manifest(args.source, args.destination)
    print(f"{len(files) - failures}/{len(files)} instances migrées vers {args.destination}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
