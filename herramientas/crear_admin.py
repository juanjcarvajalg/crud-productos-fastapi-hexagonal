"""
Promueve a ADMIN el usuario indicado.

Uso:
    python herramientas/crear_admin.py correo@ejemplo.com

Este script NO modifica el backend: utiliza la sesion y los modelos
que ya existen en infrastructure para cambiar el rol en la base de datos.
"""

import sys
from pathlib import Path

# Permite ejecutar el script desde la raiz del proyecto
RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ))

from infrastructure.database import SessionLocal, UsuarioORM


def main():

    if len(sys.argv) != 2:
        print("Uso: python herramientas/crear_admin.py correo@ejemplo.com")
        return 1

    email = sys.argv[1].strip().lower()

    db = SessionLocal()

    try:

        usuario = (
            db.query(UsuarioORM)
            .filter(UsuarioORM.email == email)
            .first()
        )

        if usuario is None:
            print(f"No existe ningun usuario con el email {email}.")
            return 1

        usuario.rol = "ADMIN"
        db.commit()

        print(f"Usuario {usuario.nombre} ({usuario.email}) ahora es ADMIN.")
        print("Cierra sesion y vuelve a entrar en la web para ver los cambios.")

        return 0

    except Exception as error:

        db.rollback()
        print(f"Error al actualizar el usuario: {error}")
        return 1

    finally:

        db.close()


if __name__ == "__main__":
    raise SystemExit(main())
