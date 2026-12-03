"""Genero un índice Markdown de una campaña sin modificar sus notas originales."""

import argparse
from pathlib import Path
from urllib.parse import quote


def build_index(root):
    """Recorro notas Markdown y ordeno sus rutas relativas para obtener una salida estable."""
    root = root.resolve()
    entries = []
    for path in sorted(root.rglob("*.md")):
        if path.is_symlink() or path.name == "INDICE.md":
            continue
        relative = path.relative_to(root).as_posix()
        label = relative.replace("[", r"\[").replace("]", r"\]")
        entries.append(f"- [{label}]({quote(relative)})")
    return "# Mi índice de campaña\n\n" + "\n".join(entries) + "\n"


def main():
    """Valido la carpeta y exijo una opción explícita antes de sobrescribir el índice."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("carpeta", type=Path)
    parser.add_argument("--actualizar", action="store_true")
    args = parser.parse_args()
    if not args.carpeta.is_dir():
        parser.error("La carpeta de campaña no existe.")
    destination = args.carpeta.resolve() / "INDICE.md"
    if destination.is_symlink():
        parser.error("El índice es un enlace simbólico; no lo sobrescribo.")
    try:
        with destination.open(
            "w" if args.actualizar else "x", encoding="utf-8"
        ) as output:
            output.write(build_index(args.carpeta))
    except FileExistsError:
        parser.error("El índice ya existe; uso --actualizar si quiero regenerarlo.")
    print(f"Generé mi índice en {destination}")


if __name__ == "__main__":
    main()
