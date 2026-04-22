from extensions import db
from flask_login import UserMixin

class Employe(UserMixin, db.Model):
    __tablename__ = 'employes'

    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(100), unique=True, nullable=False, index=True)
    mot_de_passe = db.Column(db.String(200))  # ✅ gardé pour compatibilité, mais préfère hash avec bcrypt
    is_admin = db.Column(db.Boolean, default=False)

    # 📍 Relation avec le site
    site_id = db.Column(db.Integer, db.ForeignKey('sites.id'), nullable=True)  # ✅ nullable=True si non assigné
    site = db.relationship('Site', back_populates='employes', lazy=True)

    # 🕒 Pointages de l'employé
    pointages = db.relationship('Pointage', back_populates='employe', lazy=True, cascade='all, delete-orphan')

    # 🔐 WebAuthn (empreinte / Face ID)
    credential_id = db.Column(db.LargeBinary, nullable=True)
    public_key = db.Column(db.LargeBinary, nullable=True)
    sign_count = db.Column(db.Integer, default=0)

    # 🛡️ Champs utiles
    created_at = db.Column(db.DateTime, default=db.func.now())
    updated_at = db.Column(db.DateTime, default=db.func.now(), onupdate=db.func.now())

    def __repr__(self):
        return f"<Employe {self.id} - {self.email} - Admin: {self.is_admin}>"

    @property
    def is_webauthn_enabled(self):
        """Retourne True si l'authentification biométrique est activée"""
        return bool(self.credential_id and self.public_key)

    def set_webauthn_credential(self, credential_id, public_key, sign_count=0):
        """Définir les données WebAuthn"""
        self.credential_id = credential_id
        self.public_key = public_key
        self.sign_count = sign_count
        db.session.add(self)
        db.session.commit()