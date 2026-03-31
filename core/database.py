"""
Module de gestion UNIQUE de la base de données enriched.
Remplace database.py et db_enriched.py
"""
import sqlite3
import logging
from contextlib import contextmanager
import os

# Configuration
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Pour Fly.io, utiliser le volume persistant
if os.path.exists('/data'):
    DATABASE_PATH = '/data/enriched_bus.db'
else:
    # En local, utiliser le dossier data
    DATABASE_PATH = os.path.join(BASE_DIR, 'data', 'enriched_bus.db')

@contextmanager
def get_db_connection():
    """Gestionnaire de contexte pour connexions DB"""
    conn = None
    try:
        conn = sqlite3.connect(DATABASE_PATH)
        yield conn
        conn.commit()
    except sqlite3.Error as e:
        if conn:
            conn.rollback()
        logging.error(f"Erreur DB: {e}")
        raise
    finally:
        if conn:
            conn.close()

def create_tables():
    """Crée les tables si elles n'existent pas"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Table principale des bus
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS enriched_bus_lines (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                line_name TEXT NOT NULL UNIQUE,
                cooperative TEXT,
                route_forth TEXT,
                route_back TEXT,
                color_top TEXT,
                color_middle TEXT,
                color_bottom TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Migration automatique des colonnes couleur si besoin
        columns = [c[1] for c in cursor.execute("PRAGMA table_info(enriched_bus_lines)").fetchall()]
        
        if "color_top" not in columns:
            cursor.execute("ALTER TABLE enriched_bus_lines ADD COLUMN color_top TEXT")
        if "color_middle" not in columns:
            cursor.execute("ALTER TABLE enriched_bus_lines ADD COLUMN color_middle TEXT")
        if "color_bottom" not in columns:
            cursor.execute("ALTER TABLE enriched_bus_lines ADD COLUMN color_bottom TEXT")
        
        cursor.execute('CREATE INDEX IF NOT EXISTS idx_line_name ON enriched_bus_lines(line_name)')
        logging.info("Tables créées/vérifiées avec succès")

def get_all_buses():
    """Récupère toutes les lignes de bus"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, line_name, cooperative, route_forth, route_back, 
                   color_top, color_middle, color_bottom 
            FROM enriched_bus_lines
            ORDER BY line_name
        ''')
        return cursor.fetchall()

def search_buses_by_stop(stop_name):
    """Recherche les bus passant par un arrêt"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, line_name, cooperative, route_forth, route_back,
                   color_top, color_middle, color_bottom
            FROM enriched_bus_lines 
            WHERE LOWER(route_forth) LIKE ? OR LOWER(route_back) LIKE ?
        ''', (f'%{stop_name.lower()}%', f'%{stop_name.lower()}%'))
        return cursor.fetchall()

def upsert_bus(line_name, cooperative, route_forth, route_back, 
               color_top=None, color_middle=None, color_bottom=None):
    """Ajoute ou met à jour une ligne de bus"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        
        # Vérifier si existe
        cursor.execute('SELECT id FROM enriched_bus_lines WHERE line_name = ?', (line_name,))
        exists = cursor.fetchone()
        
        if exists:
            cursor.execute('DELETE FROM enriched_bus_lines WHERE line_name = ?', (line_name,))
        
        # Insérer
        cursor.execute('''
            INSERT INTO enriched_bus_lines 
            (line_name, cooperative, route_forth, route_back, color_top, color_middle, color_bottom)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (line_name, cooperative, route_forth, route_back, color_top, color_middle, color_bottom))
        
        logging.info(f"Ligne {line_name} {'mise à jour' if exists else 'ajoutée'} avec succès")
        return True

def delete_bus(line_name):
    """Supprime une ligne de bus"""
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute('DELETE FROM enriched_bus_lines WHERE line_name = ?', (line_name,))
        success = cursor.rowcount > 0
        if success:
            logging.info(f"Ligne {line_name} supprimée avec succès")
        return success
