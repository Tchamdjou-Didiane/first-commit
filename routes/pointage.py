from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from models import db, Pointage, Site
from datetime import datetime
from utils.gps import get_site_if_in_range  # ✅ Utilise la fonction correcte

pointage_bp = Blueprint('pointage', __name__, url_prefix="/api")

@pointage_bp.route("/pointer", methods=["POST"])
@login_required
def pointer():
    data = request.get_json()

    # ✅ Validation des données entrantes
    if not data or 'latitude' not in data or 'longitude' not in data:
        return jsonify({"error": "Latitude et longitude requises"}), 400

    try:
        lat = float(data["latitude"])
        lon = float(data["longitude"])
    except (ValueError, TypeError):
        return jsonify({"error": "Latitude/longitude doivent être des nombres"}), 400

    # ✅ Trouver le site correspondant (pas fixe sur current_user.site)
    site = get_site_if_in_range(lat, lon, Site.query.all())

    if not site:
        return jsonify({"error": "Vous n'êtes pas dans un site autorisé"}), 403

    # ✅ Vérifier si déjà pointé aujourd'hui
    today = datetime.now().date()
    exist = Pointage.query.filter_by(employe_id=current_user.id, date=today).first()

    if exist:
        return jsonify({"error": "Vous avez déjà pointé aujourd'hui"}), 409

    # ✅ Enregistrer le pointage
    heure = datetime.now().time()
    statut = "Présent"
    if heure > datetime.strptime("08:00", "%H:%M").time():
        statut = "Retard"

    pointage = Pointage(
        employe_id=current_user.id,
        date=today,
        heure_arrivee=heure,
        statut=statut,
        site_id=site.id  # ✅ Lier au site trouvé
    )

    db.session.add(pointage)
    db.session.commit()

    return jsonify({
        "success": True,
        "message": f"Pointage enregistré : {statut}",
        "site": site.nom,
        "heure": heure.strftime("%H:%M")
    })