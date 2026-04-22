from app import create_app
from extensions import db
from models import Employe
from werkzeug.security import generate_password_hash

# ========================
# UTILISATEURS À CRÉER
# ========================
USERS = [
    {
        "email": "admin@pointage.com",
        "password": "admin123",
        "is_admin": True
    },
    {
        "email": "employe1@pointage.com",
        "password": "employe123",
        "is_admin": False
    },
    {
        "email": "employe2@pointage.com",
        "password": "employe123",
        "is_admin": False
    },
    # Ajoute ici les autres utilisateurs
]

# ========================
# CRÉATION DES UTILISATEURS
# ========================
app = create_app()

with app.app_context():
    for user_data in USERS:
        email = user_data["email"]
        password = user_data["password"]
        is_admin = user_data["is_admin"]

        # Vérifier si l'utilisateur existe déjà
        user = Employe.query.filter_by(email=email).first()
        if user:
            print(f"⚠️  Utilisateur {email} déjà existant — ignoré")
            continue

        # Créer l'utilisateur
        user = Employe(
            email=email,
            mot_de_passe=generate_password_hash(password),
            is_admin=is_admin
        )

        db.session.add(user)
        print(f"✅  Utilisateur {email} créé avec succès")

    db.session.commit()
    print("✔️  Tous les utilisateurs ont été créés")