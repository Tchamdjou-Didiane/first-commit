// ========================
// GESTION DU POINTAGE (GPS + WEBAUTHN)
// ========================
class PointageApp {
    constructor() {
        this.userLat = null;
        this.userLon = null;
        this.credentialId = null;
        this.signature = null;
        this.isWebAuthnEnabled = false;
        this.siteName = null;
        this.hasPermission = false;
        this.isProcessing = false;

        this.init();
    }

    async init() {
        this.checkWebAuthnSupport();
        this.bindEvents();
        await this.askGpsPermission();
        this.updateGpsStatus();
    }

    // ========================
    // VÉRIFIER LE SUPPORT DE WEBAUTHN
    // ========================
    checkWebAuthnSupport() {
        if (!window.PublicKeyCredential) {
            this.showAlert("⚠️ WebAuthn non supporté par votre navigateur", "warning");
            return;
        }
        this.isWebAuthnEnabled = true;
    }

    // ========================
    // DEMANDER LA PERMISSION GPS
    // ========================
    async askGpsPermission() {
        if (!navigator.geolocation) {
            this.showAlert("📍 Géolocalisation non disponible", "danger");
            return;
        }

        try {
            const position = await new Promise((resolve, reject) => {
                navigator.geolocation.getCurrentPosition(resolve, reject, {
                    enableHighAccuracy: true,
                    timeout: 5000,
                    maximumAge: 0
                });
            });

            this.userLat = position.coords.latitude;
            this.userLon = position.coords.longitude;
            this.hasPermission = true;
            this.updateGpsStatus();

        } catch (err) {
            this.showAlert(`📍 GPS refusé ou indisponible: ${err.message}`, "danger");
            this.hasPermission = false;
        }
    }

    // ========================
    // MISE À JOUR DU STATUT GPS
    // ========================
    updateGpsStatus() {
        const status = document.getElementById('gps-status');
        if (!status) return;

        if (this.hasPermission) {
            status.innerHTML = `✅ GPS activé : ${this.userLat.toFixed(6)}, ${this.userLon.toFixed(6)}`;
            status.style.color = 'green';
        } else {
            status.innerHTML = '❌ GPS désactivé ou refusé';
            status.style.color = 'red';
        }
    }

    // ========================
    // RÉCUPÉRER LES OPTIONS WEBAUTHN
    // ========================
    async getWebAuthnOptions() {
        try {
            const response = await fetch('/webauthn/login_options?email=' + encodeURIComponent(document.getElementById('email').value));
            const data = await response.json();

            if (data.error) {
                this.showAlert(data.error, "danger");
                return null;
            }

            return data;

        } catch (err) {
            this.showAlert(`❌ Erreur WebAuthn: ${err.message}`, "danger");
            return null;
        }
    }

    // ========================
    // LANCER L'AUTHENTIFICATION WEBAUTHN
    // ========================
    async startWebAuthnLogin() {
        const options = await this.getWebAuthnOptions();
        if (!options) return;

        try {
            const credential = await navigator.credentials.get({
                publicKey: options
            });

            this.credentialId = credential.id;
            this.signature = credential.response.signature;

            this.showAlert("✔️ Authentification biométrique réussie", "success");

        } catch (err) {
            this.showAlert(`❌ Échec de l'authentification: ${err.message}`, "danger");
        }
    }

    // ========================
    // ENVOYER LE POINTAGE AU BACKEND
    // ========================
    async sendPointage() {
        if (!this.hasPermission) {
            this.showAlert("📍 Veuillez activer le GPS", "warning");
            return;
        }

        const payload = {
            latitude: this.userLat,
            longitude: this.userLon
        };

        // Ajouter les données WebAuthn si activé
        if (this.isWebAuthnEnabled && this.credentialId && this.signature) {
            payload.credential_id = this.credentialId;
            payload.signature = this.signature;
        }

        // Désactiver les boutons pendant l'envoi
        this.disableButtons();

        try {
            const response = await fetch('/pointer', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(payload)
            });

            const result = await response.json();

            if (result.success) {
                this.showAlert(result.message, "success");
                this.siteName = result.site;
                document.getElementById('site-name').innerText = this.siteName;
                document.getElementById('pointage-time').innerText = result.heure;
                document.getElementById('pointage-status').innerText = result.statut;

            } else {
                this.showAlert(result.error || "Erreur inconnue", "danger");
            }

        } catch (err) {
            this.showAlert(`❌ Erreur réseau: ${err.message}`, "danger");
        } finally {
            this.enableButtons();
        }
    }

    // ========================
    // DÉSACTIVER LES BOUTONS
    // ========================
    disableButtons() {
        const btnBio = document.getElementById('btn-bio');
        const btnPointage = document.getElementById('btn-pointage');
        if (btnBio) btnBio.disabled = true;
        if (btnPointage) btnPointage.disabled = true;
    }

    // ========================
    // ACTIVER LES BOUTONS
    // ========================
    enableButtons() {
        const btnBio = document.getElementById('btn-bio');
        const btnPointage = document.getElementById('btn-pointage');
        if (btnBio) btnBio.disabled = false;
        if (btnPointage) btnPointage.disabled = false;
    }

    // ========================
    // AFFICHER UN MESSAGE D'ALERTE
    // ========================
    showAlert(message, type = "info") {
        const alertDiv = document.createElement('div');
        alertDiv.className = `alert alert-${type} mt-3`;
        alertDiv.innerText = message;

        const container = document.getElementById('alert-container');
        if (container) {
            container.innerHTML = '';
            container.appendChild(alertDiv);
        }

        // Disparaît après 5 secondes
        setTimeout(() => {
            if (container) container.innerHTML = '';
        }, 5000);
    }

    // ========================
    // LIER LES ÉVÉNEMENTS
    // ========================
    bindEvents() {
        // Bouton "Pointage"
        const btnPointage = document.getElementById('btn-pointage');
        if (btnPointage) {
            btnPointage.addEventListener('click', () => this.sendPointage());
        }

        // Bouton "Authentification biométrique"
        const btnBio = document.getElementById('btn-bio');
        if (btnBio) {
            btnBio.addEventListener('click', () => this.startWebAuthnLogin());
        }
    }
}

// ========================
// LANCER L'APP AU CHARGEMENT
// ========================
document.addEventListener('DOMContentLoaded', () => {
    new PointageApp();
});