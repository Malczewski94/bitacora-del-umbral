"""Genero mi configuración local sin sobrescribir un archivo existente."""

from pathlib import Path
import secrets

base_dir = Path(__file__).resolve().parent.parent
content = (base_dir / ".env.example").read_text(encoding="utf-8")
content = content.replace("SECRET_KEY=\n", f"SECRET_KEY={secrets.token_urlsafe(64)}\n")
try:
    with (base_dir / ".env").open("x", encoding="utf-8") as output:
        output.write(content)
except FileExistsError:
    print("Conservo mi .env existente; no sobrescribo su configuración.")
else:
    print("Creé mi .env con una clave aleatoria de desarrollo.")
