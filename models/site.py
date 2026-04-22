from extensions import db
from datetime import datetime

class Site(db.Model):
    __tablename__ = 'sites'

    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False, index=True)  # ✅ index pour les recherches rapides
    latitude = db.Column(db.Float, nullable=False)
    longitude = db.Column(db.Float, nullable=False)
    rayon_km = db.Column(db.Float, nullable=False, default=0.5)  # ✅ nullable=False + default
    created_at = db.Column(db.DateTime, default=datetime.utcnow)  # ✅ date de création
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)  # ✅ auto-update

    def __repr__(self):
        return f"<Site {self.id} - {self.nom} ({self.latitude}, {self.longitude}) - {self.rayon_km}km>"
    
    employes = db.relationship('Employe', back_populates='site')
    pointages = db.relationship('Pointage', back_populates='site', lazy=True)

    @property
    def rayon_meters(self):
        """Retourne le rayon en mètres (pour les calculs GPS)"""
        return self.rayon_km * 1000

    def is_user_in_range(self, user_lat, user_lon):
        """
        Vérifie si un utilisateur est dans le périmètre du site (en mètres)
        Utilise la formule haversine pour la distance GPS
        """
        from math import radians, cos, sin, asin, sqrt

        R = 6371000  # rayon de la Terre en mètres
        lat1, lon1 = radians(self.latitude), radians(self.longitude)
        lat2, lon2 = radians(user_lat), radians(user_lon)

        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlon/2)**2
        distance = 2 * R * asin(sqrt(a))

        return distance <= self.rayon_meters