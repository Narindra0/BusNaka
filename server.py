"""
Serveur Web Flask
"""
from flask import Flask, send_from_directory
from core import database
from interfaces.web_routes import setup_routes

app = Flask(__name__, static_folder='frontend')

# Initialiser la base de données
database.create_tables()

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
    
    # N'afficher le message qu'une seule fois (si reloader actif)
    if os.environ.get('WERKZEUG_RUN_MAIN') == 'true' or not app.debug:
        print("🚀 Serveur démarré sur http://localhost:5000")
    
    # Note: debug=True affichera toujours quelques infos de démarrage du debugger
    app.run(debug=True, port=5000)
