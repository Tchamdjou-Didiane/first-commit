def verify_webauthn_credential(data):
    """
    Fonction temporaire pour tester la biométrie (WebAuthn)
    """
    print("Vérification WebAuthn en cours...")
    return True
from webauthn import (
    verify_registration_response,
    verify_authentication_response,
    generate_registration_options,
    generate_authentication_options
)
from models import db, Employe
import secrets

# ========================
# CONFIGURATION
# ========================
RP_ID = "localhost"
RP_NAME = "Pointage App"
ORIGIN = "http://localhost:5000"

# ========================
# VÉRIFIER L'INSCRIPTION BIO
# ========================
def verify_registration(credential, challenge, user_id, user_email):
    """
    Vérifie la réponse de l'inscription biométrique
    Retourne un dictionnaire avec les données de la clé
    """
    try:
        verification = verify_registration_response(
            credential=credential,
            expected_challenge=bytes.fromhex(challenge),
            expected_origin=ORIGIN,
            expected_rp_id=RP_ID,
        )
    except Exception as e:
        return {"error": str(e)}

    return {
        "credential_id": verification.credential_id,
        "public_key": verification.credential_public_key,
        "sign_count": verification.sign_count,
        "user_id": user_id,
        "user_email": user_email
    }

# ========================
# VÉRIFIER L'AUTHENTIFICATION BIO
# ========================
def verify_authentication(credential, challenge, user):
    """
    Vérifie la réponse de l'authentification biométrique
    Retourne un dictionnaire avec les données de la clé
    """
    try:
        verification = verify_authentication_response(
            credential=credential,
            expected_challenge=bytes.fromhex(challenge),
            expected_origin=ORIGIN,
            expected_rp_id=RP_ID,
            credential_public_key=user.public_key,
            credential_current_sign_count=user.sign_count,
        )
    except Exception as e:
        return {"error": str(e)}

    return {
        "new_sign_count": verification.new_sign_count,
        "user_id": user.id
    }

# ========================
# GÉNÉRER LES OPTIONS D'INSCRIPTION
# ========================
def generate_registration_options_for_user(user):
    """
    Génère les options pour l'enregistrement de la clé biométrique
    """
    challenge = secrets.token_bytes(32)
    options = generate_registration_options(
        rp_id=RP_ID,
        rp_name=RP_NAME,
        user_id=str(user.id),
        user_name=user.email,
        user_display_name=user.email,
        attestation="none",  # Pour les tests — en prod : "direct" ou "indirect"
    )

    return {
        "options": dict(options),
        "challenge": challenge.hex()
    }

# ========================
# GÉNÉRER LES OPTIONS D'AUTHENTIFICATION
# ========================
def generate_authentication_options_for_user(user):
    """
    Génère les options pour l'authentification biométrique
    """
    challenge = secrets.token_bytes(32)
    options = generate_authentication_options(
        rp_id=RP_ID,
        allow_credentials=[{
            "id": user.credential_id,
            "type": "public-key",
            "transports": ["usb", "nfc", "ble", "internal"],
        }],
    )

    return {
        "options": dict(options),
        "challenge": challenge.hex()
    }

# ========================
# METTRE À JOUR LES DONNÉES DE L'UTILISATEUR
# ========================
def update_user_webauthn_data(user, credential_id, public_key, sign_count):
    """
    Met à jour les données WebAuthn de l'utilisateur
    """
    user.credential_id = credential_id
    user.public_key = public_key
    user.sign_count = sign_count
    db.session.commit()