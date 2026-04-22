from flask import Blueprint, request, session, jsonify
from flask_login import login_required, current_user, login_user
from models import db, Employe
from webauthn import (
    generate_registration_options,
    verify_registration_response,
    generate_authentication_options,
    verify_authentication_response
)
import secrets
import os

webauthn_bp = Blueprint("webauthn", __name__, url_prefix='/webauthn')

# ========================
# CONFIGURATION
# ========================
RP_ID = os.environ.get('RENDER_EXTERNAL_HOSTNAME', 'localhost')
RP_NAME = "Pointage App"
ORIGIN = f"https://{RP_ID}" if RP_ID != "localhost" else "http://localhost:5000"

# ========================
# INSCRIPTION (enregistrement de la clé biométrique)
# ========================
@webauthn_bp.route("/register_options", methods=["GET"])
@login_required
def register_options():
    """Génère les options pour l'enregistrement de la clé biométrique"""
    challenge = secrets.token_bytes(32)  # ✅ Génère un challenge sécurisé
    session["challenge"] = challenge.hex()  # ✅ Stocke dans la session

    options = generate_registration_options(
        rp_id=RP_ID,
        rp_name=RP_NAME,
        user_id=str(current_user.id),
        user_name=current_user.email,
        user_display_name=current_user.email,
        attestation="none",  # ✅ Pour les tests — en prod : "direct" ou "indirect"
    )

    return jsonify(options=dict(options))

@webauthn_bp.route("/register_verify", methods=["POST"])
@login_required
def register_verify():
    """Vérifie la réponse de l'inscription biométrique"""
    data = request.get_json()
    challenge = bytes.fromhex(session.get("challenge"))

    try:
        verification = verify_registration_response(
            credential=data,
            expected_challenge=challenge,
            expected_origin=ORIGIN,
            expected_rp_id=RP_ID,
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 400

    # ✅ Sauvegarde les données dans l'employé
    current_user.credential_id = verification.credential_id
    current_user.public_key = verification.credential_public_key
    current_user.sign_count = verification.sign_count

    db.session.commit()

    return jsonify({"status": "ok", "message": "Clé biométrique enregistrée"})

# ========================
# AUTHENTIFICATION (login avec empreinte / Face ID)
# ========================
@webauthn_bp.route("/login_options", methods=["GET"])
def login_options():
    """Génère les options pour l'authentification biométrique"""
    email = request.args.get("email")
    if not email:
        return jsonify({"error": "Email requis"}), 400

    user = Employe.query.filter_by(email=email).first()
    if not user:
        return jsonify({"error": "Utilisateur introuvable"}), 404

    if not user.credential_id:
        return jsonify({"error": "Aucune clé biométrique enregistrée"}), 400

    challenge = secrets.token_bytes(32)
    session["challenge"] = challenge.hex()
    session["user_id"] = user.id  # ✅ Stocke l'id pour le login après vérification

    options = generate_authentication_options(
        rp_id=RP_ID,
        allow_credentials=[{
            "id": user.credential_id,
            "type": "public-key",
            "transports": ["usb", "nfc", "ble", "internal"],
        }],
    )

    return jsonify(options=dict(options))

@webauthn_bp.route("/login_verify", methods=["POST"])
def login_verify():
    """Vérifie la réponse de l'authentification biométrique"""
    data = request.get_json()
    challenge = bytes.fromhex(session.get("challenge"))
    user_id = session.get("user_id")

    if not user_id:
        return jsonify({"error": "Session expirée"}), 401

    user = Employe.query.get(user_id)
    if not user:
        return jsonify({"error": "Utilisateur introuvable"}), 404

    try:
        verification = verify_authentication_response(
            credential=data,
            expected_challenge=challenge,
            expected_origin=ORIGIN,
            expected_rp_id=RP_ID,
            credential_public_key=user.public_key,
            credential_current_sign_count=user.sign_count,
        )
    except Exception as e:
        return jsonify({"error": str(e)}), 400

    # ✅ Met à jour le sign_count et connecte l'utilisateur
    user.sign_count = verification.new_sign_count
    db.session.commit()

    login_user(user)

    return jsonify({"status": "ok", "message": "Connecté avec succès"})