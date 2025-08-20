import os
import sys

# Ensure project root (one level up) is on sys.path so 'app' and 'models' are importable
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(CURRENT_DIR)
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from app import create_app
from models import db, Usuario, Rol

TARGET_USERS = ["admin", "dgarcia"]
TARGET_ROLE = "admin"


def ensure_admin_role():
    role = Rol.query.filter_by(nombre=TARGET_ROLE).first()
    if role is None:
        role = Rol(nombre=TARGET_ROLE, descripcion="Administrador del sistema", activo=True)
        db.session.add(role)
        db.session.commit()
        print(f"[OK] Rol creado: {TARGET_ROLE}")
    else:
        print(f"[INFO] Rol ya existe: {TARGET_ROLE}")
    return role


def assign_role_to_users(role: Rol):
    assigned = []
    skipped = []
    missing_users = []

    for username in TARGET_USERS:
        user = Usuario.query.filter_by(username=username).first()
        if not user:
            missing_users.append(username)
            continue
        if role in user.roles:
            skipped.append(username)
            continue
        user.roles.append(role)
        assigned.append(username)

    if assigned:
        db.session.commit()

    return assigned, skipped, missing_users


def main():
    app = create_app()
    with app.app_context():
        print("--- Asignación de rol admin a usuarios predefinidos ---")
        role = ensure_admin_role()
        assigned, skipped, missing = assign_role_to_users(role)

        print("\nResumen:")
        if assigned:
            print(f"  [+] Rol '{TARGET_ROLE}' asignado a: {', '.join(assigned)}")
        else:
            print("  [=] No se realizaron asignaciones nuevas")
        if skipped:
            print(f"  [=] Ya tenían el rol: {', '.join(skipped)}")
        if missing:
            print(f"  [!] Usuarios no encontrados: {', '.join(missing)}")
        print("--- Fin ---")


if __name__ == "__main__":
    main()
