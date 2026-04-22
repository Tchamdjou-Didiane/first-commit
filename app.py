# with app.app_context():
#     db.create_all()
#     _ensure_sqlite_schema(app)
from flask import Flask

from config import Config
from extensions import db, login_manager

print("APP STARTING...")
def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config)
    # S'assurer que `instance/` existe (SQLite ne crée pas le dossier)
    import os

    os.makedirs(app.instance_path, exist_ok=True)

    # Extensions
    db.init_app(app)
    login_manager.init_app(app)

    # Blueprints
    from routes.auth import auth_bp
    from routes.admin import admin_bp
    from routes.pointage import pointage_bp
    from routes.webauthn import webauthn_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(pointage_bp)
    app.register_blueprint(webauthn_bp)

    @login_manager.user_loader
    def load_user(user_id: str):
        from models.user import Employe

        try:
            return Employe.query.get(int(user_id))
        except (TypeError, ValueError):
            return None

    @app.errorhandler(404)
    def page_not_found(_e):
        return "❌ Page non trouvée", 404

    @app.errorhandler(500)
    def internal_error(_e):
        return "🟥 Erreur interne", 500

    with app.app_context():
        db.create_all()
        _ensure_sqlite_schema(app)

    return app


def _ensure_sqlite_schema(app: Flask) -> None:
    """
    Mini-migration pour SQLite en dev: `create_all()` ne modifie pas les tables existantes.
    Ici on s'assure que certaines colonnes nécessaires existent.
    """
    uri: str = app.config.get("SQLALCHEMY_DATABASE_URI", "")
    if not uri.startswith("sqlite:///"):
        return

    import os
    import sqlite3

    # sqlite:///relative/path.db -> relative to current working directory
    db_path = uri.replace("sqlite:///", "", 1)
    if not os.path.exists(db_path):
        return

    con = sqlite3.connect(db_path)
    try:
        cur = con.cursor()
        cur.execute("PRAGMA table_info(pointages)")
        cols = {row[1] for row in cur.fetchall()}  # row[1] = column name
        if "site_id" not in cols:
            cur.execute("ALTER TABLE pointages ADD COLUMN site_id INTEGER")
            con.commit()
    finally:
        con.close()


# Expose `app` for scripts (ex: create_user.py)
app = create_app()


if __name__ == "__main__":
    app.run(debug=True)