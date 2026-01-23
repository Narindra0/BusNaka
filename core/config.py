"""
Configuration du système de gestion des lignes de bus.

Ce module contient toutes les constantes et paramètres de configuration
utilisés dans l'application.
"""

import logging
import os

# Détermination du chemin racine du projet
# On est dans src/config.py, donc le dossier parent du dossier parent est la racine
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, 'data')
LOGS_DIR = os.path.join(BASE_DIR, 'logs')

# Configuration de la base de données
DATABASE_NAME = os.path.join(DATA_DIR, 'bus_database.db')
ENRICHED_DATABASE_NAME = os.path.join(DATA_DIR, 'enriched_bus.db')

# Configuration du logging
LOG_FILE = os.path.join(LOGS_DIR, 'bus_system.log')
LOG_LEVEL = logging.INFO
LOG_FORMAT = '%(asctime)s - %(levelname)s - %(message)s'

# Messages d'interface utilisateur
MENU_TITLE = "SYSTÈME DE GESTION DES LIGNES DE BUS"
MENU_OPTIONS = {
    '1': "➕ Ajouter une ligne de bus",
    '2': "🔍 Trouver une ligne de bus",
    '3': "📋 Afficher la liste des bus",
    '4': "🗺️  Afficher les arrêts d'une ligne de bus",
    '5': "🎯 Trouver mon bus",
    '0': "🚪 Quitter"
}

# Messages de succès
MSG_SUCCESS_ADD = "[REUSSI] Ligne {} ajoutée avec succès."
MSG_SUCCESS_UPDATE = "[REUSSI] La ligne de bus a été mise à jour avec succès."
MSG_SUCCESS_DELETE = "[REUSSI] La ligne de bus a été supprimée avec succès."

# Messages d'erreur
MSG_ERROR_DB = "[ERREUR] Erreur de base de données: {}"
MSG_ERROR_INVALID_INPUT = "[ERREUR] Entrée invalide. Veuillez réessayer."
MSG_ERROR_EMPTY_INPUT = "[ERREUR] Ce champ ne peut pas être vide."
MSG_ERROR_NO_BUS_FOUND = "[ERREUR] Aucune ligne de bus trouvée avec cet ID."
MSG_ERROR_NO_BUSES = "[INFO] Aucune ligne de bus enregistrée."

# Messages d'information
MSG_INFO_GOODBYE = "Merci d'avoir utilisé le programme. Au revoir!"
MSG_INFO_CANCELLED = "ℹ️  Opération annulée."

# Constantes de validation
MIN_BUS_NUMBER_LENGTH = 1
MAX_BUS_NUMBER_LENGTH = 10
MIN_ROUTE_LENGTH = 1
