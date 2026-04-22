from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file, jsonify
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import pandas as pd
import io

from models import db, Employe, Pointage, Site
from utils.gps import get_site_if_in_range  # ✅ tu vas créer ce fichier
from utils.webauthn import verify_webauthn_credential  # ✅ tu vas créer ce fichier

# ========================
# BLUEPRINT (meilleure pratique que @app.route)
# ========================
auth_bp = Blueprint('auth', __name__, url_prefix='/')

# ========================
# LOGIN
# ========================
@auth_bp.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        user = Employe.query.filter_by(email=email).first()

        if user and check_password_hash(user.mot_de_passe, password):
            login_user(user)
            # Redirection selon le rôle
            if user.is_admin:
                return redirect(url_for("admin.dashboard"))
            return redirect(url_for("auth.dashboard"))
        else:
            flash("Email ou mot de passe incorrect", "danger")

    return render_template("login.html")

# ========================
# REGISTER (optionnel — à désactiver en prod)
# ========================
@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        if Employe.query.filter_by(email=email).first():
            flash("Cet email existe déjà", "warning")
            return redirect(url_for('auth.register'))

        user = Employe(
            email=email,
            mot_de_passe=generate_password_hash(password),
            is_admin=False
        )
        db.session.add(user)
        db.session.commit()

        flash("Compte créé avec succès", "success")
        return redirect(url_for('auth.login'))

    return render_template("register.html")

# ========================
# POINTAGE (avec GPS + WebAuthn)
# ========================
@auth_bp.route("/pointer", methods=["GET", "POST"])
@login_required
def pointer():
    if request.method == "POST":
        # 1. Vérifier la géolocalisation
        user_lat = request.form.get('latitude')
        user_lon = request.form.get('longitude')

        if not user_lat or not user_lon:
            return jsonify({"error": "Latitude et longitude requises"}), 400

        # 2. Trouver le site
        site = get_site_if_in_range(float(user_lat), float(user_lon), Site.query.all())
        if not site:
            return jsonify({"error": "Vous n'êtes pas dans un site autorisé"}), 403

        # 3. Vérifier WebAuthn (si configuré)
        if current_user.is_webauthn_enabled:
            credential_id = request.form.get('credential_id')
            signature = request.form.get('signature')
            if not credential_id or not signature:
                return jsonify({"error": "Authentification biométrique requise"}), 401

            # ✅ À implémenter : vérifier la signature avec webauthn
            if not verify_webauthn_credential(current_user, credential_id, signature):
                return jsonify({"error": "Authentification biométrique échouée"}), 401

        # 4. Enregistrer le pointage
        today = datetime.now().date()
        exist = Pointage.query.filter_by(employe_id=current_user.id, date=today).first()

        if exist:
            return jsonify({"error": "Vous avez déjà pointé aujourd'hui"}), 409

        heure_actuelle = datetime.now().time()
        statut = "Présent"
        if heure_actuelle > datetime.strptime("08:00", "%H:%M").time():
            statut = "Retard"

        pointage = Pointage(
            employe_id=current_user.id,
            date=today,
            heure_arrivee=heure_actuelle,
            statut=statut,
            site_id=site.id  # ✅ lien avec le site
        )

        db.session.add(pointage)
        db.session.commit()

        return jsonify({
            "success": True,
            "message": f"Pointage enregistré : {statut}",
            "site": site.nom
        })

    # Si GET : afficher la page de pointage (avec GPS + WebAuthn)
    return render_template("pointer.html", user=current_user)

# ========================
# DASHBOARD
# ========================
@auth_bp.route("/dashboard", methods=["GET", "POST"])
@login_required
def dashboard():
    # Les admins ont leur dashboard dédié
    if current_user.is_admin:
        return redirect(url_for("admin.dashboard"))

    query = Pointage.query.filter_by(employe_id=current_user.id)

    date_debut = request.form.get("date_debut")
    date_fin = request.form.get("date_fin")

    if date_debut and date_fin:
        try:
            date_debut = datetime.strptime(date_debut, "%Y-%m-%d").date()
            date_fin = datetime.strptime(date_fin, "%Y-%m-%d").date()
            query = query.filter(Pointage.date.between(date_debut, date_fin))
        except ValueError:
            flash("Format de date invalide", "danger")

    pointages = query.order_by(Pointage.date.desc(), Pointage.heure_arrivee.desc()).all()
    recent_pointages = pointages[:10]
    total_pointages = len(pointages)
    total_present = sum(1 for p in pointages if p.statut == "Présent")
    total_retard = sum(1 for p in pointages if p.statut == "Retard")

    return render_template(
        "dashboard.html",
        pointages=pointages,
        recent_pointages=recent_pointages,
        total_pointages=total_pointages,
        total_present=total_present,
        total_retard=total_retard,
    )

# ========================
# LOGOUT
# ========================
@auth_bp.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for("auth.login"))

# ========================
# EXPORT EXCEL
# ========================
@auth_bp.route("/export_excel")
@login_required
def export_excel():
    pointages = Pointage.query.filter_by(employe_id=current_user.id).all()

    df = pd.DataFrame([{
        "Date": p.date,
        "Heure": p.heure_arrivee,
        "Statut": p.statut,
        "Site": p.site.nom if p.site else "Inconnu"
    } for p in pointages])

    output = io.BytesIO()
    df.to_excel(output, index=False, engine='openpyxl')
    output.seek(0)

    return send_file(output, download_name="pointages.xlsx", as_attachment=True)