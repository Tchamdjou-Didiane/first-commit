from extensions import db
from datetime import datetime

class Pointage(db.Model):
    __tablename__ = 'pointages'

    id = db.Column(db.Integer, primary_key=True)
    employe_id = db.Column(db.Integer, db.ForeignKey('employes.id'), nullable=False)
    site_id = db.Column(db.Integer, db.ForeignKey('sites.id'), nullable=True)
    date = db.Column(db.Date, nullable=False, default=datetime.utcnow().date)
    heure_arrivee = db.Column(db.Time, nullable=False, default=datetime.utcnow().time)
    statut = db.Column(db.String(50), nullable=False, default='valide')  # ou 'en_attente', 'annule'

    # Relation avec Employe
    employe = db.relationship('Employe', back_populates='pointages', lazy=True)
    site = db.relationship('Site', back_populates='pointages', lazy=True)

    def __repr__(self):
        return f"<Pointage {self.id} - Employé {self.employe_id} - {self.date} {self.heure_arrivee}>"

    @property
    def horaire_formate(self):
        """Retourne l'heure d'arrivée sous forme lisible (ex: 08:30)"""
        return self.heure_arrivee.strftime("%H:%M") if self.heure_arrivee else "N/A"