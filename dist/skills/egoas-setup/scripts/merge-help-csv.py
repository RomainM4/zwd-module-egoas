#!/usr/bin/env python3
"""
merge-help-csv.py — Script standard BMad pour merger le module-help.csv.

Pattern anti-zombie : purge les lignes du module (colonne 0 = module-code)
dans le fichier cible, puis ecrit les lignes du fichier source. Evite les
entrees orphelines apres re-setup ou desinstallation.

Usage :
    python3 merge-help-csv.py \\
        --target "{project-root}/_bmad/module-help.csv" \\
        --source ./assets/module-help.csv \\
        --module-code egoas

Sur Windows sans python3, utiliser 'py' a la place.
"""
import argparse
import csv
import sys
from pathlib import Path

EXPECTED_HEADER = [
    "module", "skill", "display-name", "menu-code", "description", "action",
    "args", "phase", "after", "before", "required", "output-location", "outputs"
]


def read_csv(path):
    p = Path(path)
    if not p.exists():
        return None, []
    with p.open("r", encoding="utf-8", newline="") as f:
        reader = csv.reader(f)
        rows = list(reader)
    if not rows:
        return None, []
    header = rows[0]
    data = rows[1:]
    return header, data


def write_csv(path, header, rows):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with p.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, quoting=csv.QUOTE_MINIMAL)
        writer.writerow(header)
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description="Merge module-help.csv (anti-zombie)")
    parser.add_argument("--target", required=True, help="Path to {project-root}/_bmad/module-help.csv")
    parser.add_argument("--source", required=True, help="Path to ./assets/module-help.csv (source)")
    parser.add_argument("--module-code", required=True, help="Module code (e.g. 'egoas' matches 'egoas' rows)")
    args = parser.parse_args()

    module_code_lower = args.module_code.lower()

    source_header, source_rows = read_csv(args.source)
    if source_header is None:
        sys.stderr.write(f"ERREUR : source introuvable ou vide : {args.source}\n")
        sys.exit(1)

    if source_header != EXPECTED_HEADER:
        sys.stderr.write(
            f"ATTENTION : header source different de l'attendu.\n"
            f"  Attendu : {EXPECTED_HEADER}\n"
            f"  Trouve  : {source_header}\n"
        )

    target_header, target_rows = read_csv(args.target)

    if target_header is None:
        merged_rows = []
        final_header = EXPECTED_HEADER
    else:
        purged = [r for r in target_rows if len(r) > 0 and r[0].strip().lower() != module_code_lower]
        removed_count = len(target_rows) - len(purged)
        if removed_count > 0:
            print(f"[merge-help-csv] Purge {removed_count} ligne(s) existante(s) de {module_code_lower}")
        merged_rows = purged
        final_header = target_header

    source_matching = [
        r for r in source_rows
        if len(r) > 0 and r[0].strip().lower() == module_code_lower
    ]
    if not source_matching:
        sys.stderr.write(
            f"ATTENTION : aucune ligne du module {module_code_lower} trouvee dans {args.source}\n"
        )

    merged_rows.extend(source_matching)

    write_csv(args.target, final_header, merged_rows)
    print(f"[merge-help-csv] {len(source_matching)} ligne(s) {module_code_lower} ajoutees a {args.target}")


if __name__ == "__main__":
    main()
