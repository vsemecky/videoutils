#!/usr/bin/env python3
"""
Najde duplicitní soubory v adresáři a podadresářích — podle názvu nebo obsahu.

Použití:
  python duplicities.py [Cesta/K/Adresari] [--by-content] [--ignore-case] [--json]

Příklady:
  python duplicities.py
  python duplicities.py /data --ignore-case
  python duplicities.py /data --by-content
  python duplicities.py . --json
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
from collections import defaultdict
import sys

def file_hash(path: Path) -> str:
    """Vrátí SHA-256 hex digest obsahu souboru (čte po 8 KiB blocích)."""
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        while chunk := f.read(8192):
            h.update(chunk)
    return h.hexdigest()


def iter_files(root: Path):
    """Projde strom a vrátí soubory; nepřístupné adresáře (např. lost+found) přeskočí s varováním."""
    def warn(e: OSError):
        print(f"Varování: nelze číst {e.filename}: {e.strerror}", file=sys.stderr)

    for dirpath, _, filenames in os.walk(root, onerror=warn):
        for name in filenames:
            p = Path(dirpath, name)
            if p.is_file():
                yield p


def only_duplicates(groups: dict) -> dict:
    """Sloučí shodné cesty (vznikají přes symlinky) a vrátí jen skupiny s více různými soubory."""
    unique = {k: list(dict.fromkeys(v)) for k, v in groups.items()}
    return {k: v for k, v in unique.items() if len(v) > 1}


def scan_duplicates(root: Path, ignore_case: bool = False, by_content: bool = False):
    """
    Vrátí dict: klíč = název/hash, hodnota = list cest (Path)
    pouze pro klíče, které se vyskytují vícekrát.
    """
    if by_content:
        return _scan_by_content(root)

    names = defaultdict(list)
    for p in iter_files(root):
        key = p.name.lower() if ignore_case else p.name
        names[key].append(p.resolve())

    return only_duplicates(names)


def _scan_by_content(root: Path):
    """
    Seskupí soubory podle obsahu (SHA-256).
    Optimalizace: hashuje jen soubory se shodnou velikostí.
    """
    # 1. krok — seskupit podle velikosti
    by_size = defaultdict(list)
    for p in iter_files(root):
        try:
            by_size[p.stat().st_size].append(p.resolve())
        except OSError as e:
            print(f"Varování: nelze číst {p}: {e}", file=sys.stderr)

    # 2. krok — hashovat jen skupiny se shodnou velikostí
    by_hash = defaultdict(list)
    for paths in only_duplicates(by_size).values():
        for p in paths:
            try:
                by_hash[file_hash(p)].append(p)
            except OSError as e:
                print(f"Varování: nelze číst {p}: {e}", file=sys.stderr)

    return only_duplicates(by_hash)

def main():
    parser = argparse.ArgumentParser(
        description="Najde duplicitní soubory podle názvu v adresáři a všech podadresářích."
    )
    parser.add_argument(
        "directory",
        nargs="?",
        default=".",
        help="Kořenový adresář ke skenování (default: aktuální)."
    )
    parser.add_argument(
        "--by-content",
        action="store_true",
        help="Hledat duplicity podle obsahu (SHA-256) místo názvu."
    )
    parser.add_argument(
        "--ignore-case",
        action="store_true",
        help="Ignorovat velikost písmen v názvech souborů."
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Výstup ve formátu JSON (strojově čitelný)."
    )

    args = parser.parse_args()
    root = Path(args.directory)

    if not root.exists() or not root.is_dir():
        print(f"Chyba: '{root}' není existující adresář.", file=sys.stderr)
        sys.exit(2)

    duplicates = scan_duplicates(root, ignore_case=args.ignore_case, by_content=args.by_content)
    kriterium = "obsahu" if args.by_content else "názvu"

    if args.json:
        # Převést Path -> str
        out = {
            name: [str(p) for p in paths]
            for name, paths in duplicates.items()
        }
        print(json.dumps(out, ensure_ascii=False, indent=2))
        sys.exit(0)

    if not duplicates:
        print(f"Nenalezeny žádné duplicity podle {kriterium}.")
        sys.exit(0)

    # Textový přehled
    total_groups = len(duplicates)
    total_files = sum(len(v) for v in duplicates.values())
    print(f"Nalezeno skupin duplicit: {total_groups} (celkem souborů ve skupinách: {total_files})\n")

    for name, paths in sorted(duplicates.items(), key=lambda kv: kv[0]):
        if args.by_content:
            label = f"[{name[:12]}…] {paths[0].name}"
        else:
            label = name
        print(f"➤ {label}  (výskytů: {len(paths)})")
        for p in paths:
            print(f"    - {p}")
        print()


if __name__ == "__main__":
    main()
