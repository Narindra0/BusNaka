"""
Serveur Web Flask
"""
from flask import Flask, send_from_directory
from core import database
from interfaces.web_routes import setup_routes

app = Flask(__name__, static_folder='frontend')

# Initialiser la base de données
database.create_tables()

# Note: L'initialisation Fly.io est maintenant gérée par setup_flyio.py

# Configurer les routes API
setup_routes(app)

@app.route('/')
def home():
    """Page d'accueil"""
    return send_from_directory('frontend', 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    """Servir les fichiers statiques"""
    return send_from_directory('frontend', path)

if __name__ == '__main__':
    import logging
    import os
    
    # Désactiver les logs verbeux de Flask/Werkzeug
    log = logging.getLogger('werkzeug')
    log.setLevel(logging.ERROR)
    
    # Configuration pour Fly.io
    port = int(os.environ.get('PORT', 8080))
    host = os.environ.get('HOST', '0.0.0.0')
    
    # Message de démarrage
    print(f"🚀 Serveur démarré sur {host}:{port}")
    
    # Démarrer l'application
    app.run(host=host, port=port, debug=False)
