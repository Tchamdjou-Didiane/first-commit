from app import create_app
from extensions import db
from models import Site
import json

# --------------------
# CONFIGURATION
# --------------------
SITES = [
    {
        "nom": "Douala Akwa",
        "latitude": 4.0511,
        "longitude": 9.7679,
        "rayon_km": 0.5
    },
    {
        "nom": "Yaoundé Centre",
        "latitude": 3.8480,
        "longitude": 11.5021,
        "rayon_km": 0.5
    },
    # Ajoute ici les 12 autres sites
    {
        "nom": "Bamenda",
        "latitude": 5.5165,
        "longitude": 10.1562,
        "rayon_km": 0.3
    },
    {
        "nom": "Dschang",
        "latitude": 6.0075,
        "longitude": 10.6831,
        "rayon_km": 0.4
    },
    {
        "nom": "Maroua",
        "latitude": 10.4167,
        "longitude": 14.4167,
        "rayon_km": 0.5
    },
    {
        "nom": "Garoua",
        "latitude": 10.0033,
        "longitude": 14.1880,
        "rayon_km": 0.5
    },
    {
        "nom": "Bafoussam",
        "latitude": 5.4044,
        "longitude": 10.5344,
        "rayon_km": 0.3
    },
    {
        "nom": "Bangui",
        "latitude": 4.4058,
        "longitude": 18.4886,
        "rayon_km": 0.3
    },
    {
        "nom": "Kumba",
        "latitude": 4.6467,
        "longitude": 9.1750,
        "rayon_km": 0.3
    },
    {
        "nom": "Eseka",
        "latitude": 4.5339,
        "longitude": 9.3381,
        "rayon_km": 0.3
    },
    {
        "nom": "Bertoua",
        "latitude": 4.6739,
        "longitude": 10.1117,
        "rayon_km": 0.4
    },
    {
        "nom": "Kumba North",
        "latitude": 4.6467,
        "longitude": 9.1750,
        "rayon_km": 0.3
    },
    {
        "nom": "Buea",
        "latitude": 4.5520,
        "longitude": 9.4983,
        "rayon_km": 0.3
    },
    {
        "nom": "Kumba South",
        "latitude": 4.6467,
        "longitude": 9.1750,
        "rayon_km": 0.3
    },
    {
        "nom": "Kribi",
        "latitude": 3.9617,
        "longitude": 9.6475,
        "rayon_km": 0.4
    }
]

# --------------------
# SCRIPT
# --------------------
app = create_app()

with app.app_context():
    # ✅ Vérifie s’il n’existe déjà aucun site
    if not Site.query.first():
        for site_data in SITES:
            site = Site(
                nom=site_data["nom"],
                latitude=float(site_data["latitude"]),
                longitude=float(site_data["longitude"]),
                rayon_km=float(site_data["rayon_km"])
            )
            db.session.add(site)
        db.session.commit()
        print(f"✔️ 14 sites créés avec succès")
    else:
        print("⚠️  Sites déjà présents. Aucune création.")

    # ✅ Affiche les sites créés
    sites = Site.query.all()
    print(f" → {len(sites)} sites disponibles")