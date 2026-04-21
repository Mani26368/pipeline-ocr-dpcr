"""
api.py
------
API Flask du pipeline OCR DPCR.

Endpoints :
  GET  /health          Vérification que le serveur est en ligne
  POST /extraire        Extraction depuis une image
  POST /extraire/permis         Force le pipeline permis
  POST /extraire/carte-grise    Force le pipeline carte grise

Usage :
  python api.py
  -> http://localhost:5000
"""

import os
import uuid
import tempfile
from flask import Flask, request, jsonify

from config          import GROQ_API_KEY
from pipeline        import extraire_document, extraire_permis, extraire_carte_grise
from supabase_client import sauvegarder_document
from ocr_fallback    import charger_modeles

app = Flask(__name__)

# ── Chargement des modèles OCR au démarrage ───────────────────────────────────
# (une seule fois, pas à chaque requête)
print("[api] Chargement des modèles OCR fallback...")
try:
    charger_modeles()
    print("[api] Modèles OCR prêts")
except Exception as e:
    print(f"[api] Modèles OCR non chargés (fallback indisponible) : {e}")


# ── Helpers ───────────────────────────────────────────────────────────────────

def _sauvegarder_image(fichier) -> str:
    """
    Sauvegarde le fichier uploadé dans un dossier temporaire.
    Retourne le chemin du fichier temporaire.
    """
    ext = os.path.splitext(fichier.filename)[1].lower() or ".jpg"
    tmp_path = os.path.join(tempfile.gettempdir(), f"{uuid.uuid4().hex}{ext}")
    fichier.save(tmp_path)
    return tmp_path


def _nettoyer(tmp_path: str):
    """Supprime le fichier temporaire après traitement."""
    try:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
    except Exception:
        pass


# ── Endpoints ─────────────────────────────────────────────────────────────────

@app.route("/health", methods=["GET"])
def health():
    """
    Vérification que l'API est en ligne.
    Flutter peut appeler cet endpoint au démarrage pour confirmer la connexion.
    """
    return jsonify({
        "status":  "ok",
        "version": "2.0",
        "groq":    "configuré" if GROQ_API_KEY else "manquant",
    })


@app.route("/extraire", methods=["POST"])
def extraire():
    """
    Endpoint principal.
    Détecte automatiquement le type de document (permis ou carte grise)
    et retourne le JSON structuré.

    Body : multipart/form-data
    Champ : image (fichier JPEG ou PNG)

    Réponse succès (200) :
    {
      "type_document": "permis",
      "nom": "RAMADAN ISSA ABDILLAHI",
      "date_naissance": "30/11/2000",
      ...
      "succes": true,
      "erreur": null
    }

    Réponse erreur (400 / 500) :
    {
      "succes": false,
      "erreur": "message d'erreur"
    }
    """
    if "image" not in request.files:
        return jsonify({"succes": False, "erreur": "Champ 'image' manquant"}), 400

    fichier = request.files["image"]
    if fichier.filename == "":
        return jsonify({"succes": False, "erreur": "Aucun fichier sélectionné"}), 400

    tmp_path = _sauvegarder_image(fichier)
    try:
        resultat = extraire_document(tmp_path)

        # Sauvegarde automatique dans Supabase si succès
        if resultat.get("succes"):
            sauvegarder_document(resultat)

        return jsonify(resultat), 200

    except Exception as e:
        return jsonify({"succes": False, "erreur": str(e)}), 500

    finally:
        _nettoyer(tmp_path)


@app.route("/extraire/permis", methods=["POST"])
def extraire_permis_endpoint():
    """
    Force le pipeline permis de conduire.
    Même format que /extraire.
    """
    if "image" not in request.files:
        return jsonify({"succes": False, "erreur": "Champ 'image' manquant"}), 400

    tmp_path = _sauvegarder_image(request.files["image"])
    try:
        resultat = extraire_permis(tmp_path)
        if resultat.get("succes"):
            sauvegarder_document(resultat)
        return jsonify(resultat), 200
    except Exception as e:
        return jsonify({"succes": False, "erreur": str(e)}), 500
    finally:
        _nettoyer(tmp_path)


@app.route("/extraire/carte-grise", methods=["POST"])
def extraire_carte_grise_endpoint():
    """
    Force le pipeline certificat d'immatriculation.
    Même format que /extraire.
    """
    if "image" not in request.files:
        return jsonify({"succes": False, "erreur": "Champ 'image' manquant"}), 400

    tmp_path = _sauvegarder_image(request.files["image"])
    try:
        resultat = extraire_carte_grise(tmp_path)
        if resultat.get("succes"):
            sauvegarder_document(resultat)
        return jsonify(resultat), 200
    except Exception as e:
        return jsonify({"succes": False, "erreur": str(e)}), 500
    finally:
        _nettoyer(tmp_path)


# ── Démarrage ─────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("DEBUG", "false").lower() == "true"
    print(f"[api] Démarrage sur http://0.0.0.0:{port}")
    app.run(host="0.0.0.0", port=port, debug=debug)
