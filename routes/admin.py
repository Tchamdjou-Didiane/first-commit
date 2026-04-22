from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from models import db, Employe, Site, Pointage
from datetime import datetime
from functools import wraps
from werkzeug.security import generate_password_hash

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

# 🔐 Vérification admin
def admin_required(f):
    @wraps(f)
    def wrap(*args, **kwargs):
        if not current_user.is_admin:
            flash("Accès refusé. Vous n'êtes pas administrateur.", "danger")
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return wrap

# 🏠 Dashboard admin
@admin_bp.route('/')
@login_required
@admin_required
def dashboard():
    return render_template(
        'admin.html',
        total_employes=Employe.query.count(),
        total_sites=Site.query.count(),
        total_pointages=Pointage.query.count(),
        recent_pointages=Pointage.query.order_by(Pointage.id.desc()).limit(10).all()
    )

# 👥 Employés
@admin_bp.route('/employes')
@login_required
@admin_required
def employes():
    return render_template('admin_employes.html', employes=Employe.query.all())

@admin_bp.route('/employes/new', methods=['GET', 'POST'])
@login_required
@admin_required
def new_employe():
    if request.method == 'POST':
        email = (request.form.get('email') or '').strip().lower()
        password = request.form.get('password') or ''
        site_id = request.form.get('site_id') or None
        is_admin = 'is_admin' in request.form

        if not email:
            flash("Email requis.", "danger")
            return redirect(url_for('admin.new_employe'))
        if not password:
            flash("Mot de passe requis.", "danger")
            return redirect(url_for('admin.new_employe'))
        if Employe.query.filter_by(email=email).first():
            flash("Cet email existe déjà.", "warning")
            return redirect(url_for('admin.new_employe'))

        employe = Employe(
            email=email,
            mot_de_passe=generate_password_hash(password),
            is_admin=is_admin,
            site_id=site_id
        )
        db.session.add(employe)
        db.session.commit()
        flash("Employé créé avec succès.", "success")
        return redirect(url_for('admin.employes'))

    return render_template('admin_new_employe.html', sites=Site.query.all())

# ✏️ Modifier employé
@admin_bp.route('/employes/<int:employe_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_employe(employe_id):
    employe = Employe.query.get_or_404(employe_id)

    if request.method == 'POST':
        employe.email = request.form['email']
        employe.is_admin = 'is_admin' in request.form
        employe.site_id = request.form.get('site_id') or None
        db.session.commit()
        flash("Employé mis à jour avec succès.", "success")
        return redirect(url_for('admin.employes'))

    return render_template('admin_edit_employe.html',
                           employe=employe,
                           sites=Site.query.all())

@admin_bp.route('/employes/<int:employe_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_employe(employe_id):
    employe = Employe.query.get_or_404(employe_id)
    if employe.id == current_user.id:
        flash("Impossible de supprimer votre propre compte.", "danger")
        return redirect(url_for('admin.employes'))

    db.session.delete(employe)
    db.session.commit()
    flash("Employé supprimé.", "warning")
    return redirect(url_for('admin.employes'))

# 📍 Sites
@admin_bp.route('/sites')
@login_required
@admin_required
def sites():
    return render_template('admin_sites.html', sites=Site.query.all())

# ➕ Nouveau site
@admin_bp.route('/sites/new', methods=['GET', 'POST'])
@login_required
@admin_required
def new_site():
    if request.method == 'POST':
        site = Site(
            nom=request.form['nom'],
            latitude=float(request.form['latitude']),
            longitude=float(request.form['longitude']),
            rayon_km=float(request.form.get('rayon_km') or 0.5)
        )
        db.session.add(site)
        db.session.commit()
        flash("Site créé avec succès.", "success")
        return redirect(url_for('admin.sites'))

    return render_template('admin_new_site.html')

@admin_bp.route('/sites/<int:site_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_site(site_id):
    site = Site.query.get_or_404(site_id)

    if request.method == 'POST':
        site.nom = request.form['nom']
        site.latitude = float(request.form['latitude'])
        site.longitude = float(request.form['longitude'])
        site.rayon_km = float(request.form.get('rayon_km') or 0.5)
        db.session.commit()
        flash("Site mis à jour avec succès.", "success")
        return redirect(url_for('admin.sites'))

    return render_template('admin_edit_site.html', site=site)

@admin_bp.route('/sites/<int:site_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_site(site_id):
    site = Site.query.get_or_404(site_id)

    # Détacher les relations avant suppression (site_id est nullable)
    Employe.query.filter_by(site_id=site.id).update({Employe.site_id: None})
    Pointage.query.filter_by(site_id=site.id).update({Pointage.site_id: None})

    db.session.delete(site)
    db.session.commit()
    flash("Site supprimé.", "warning")
    return redirect(url_for('admin.sites'))

# 📊 Rapports
@admin_bp.route('/rapports', methods=['GET', 'POST'])
@login_required
@admin_required
def rapports():
    query = Pointage.query

    date_debut = request.form.get("date_debut")
    date_fin = request.form.get("date_fin")

    if date_debut and date_fin:
        try:
            d1 = datetime.strptime(date_debut, "%Y-%m-%d").date()
            d2 = datetime.strptime(date_fin, "%Y-%m-%d").date()
            query = query.filter(Pointage.date.between(d1, d2))
        except ValueError:
            flash("Format de date invalide", "danger")

    return render_template('admin_rapports.html', pointages=query.all())

# 🗑️ Supprimer pointage
@admin_bp.route('/pointage/<int:pointage_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_pointage(pointage_id):
    pointage = Pointage.query.get_or_404(pointage_id)
    db.session.delete(pointage)
    db.session.commit()
    flash("Pointage supprimé.", "warning")
    return redirect(url_for('admin.rapports'))

# 📈 API stats
@admin_bp.route('/api/stats')
@login_required
@admin_required
def api_stats():
    return jsonify({
        'total_pointages': Pointage.query.count(),
        'pointages_today': Pointage.query.filter(Pointage.date == datetime.today().date()).count(),
        'sites_count': Site.query.count()
    })