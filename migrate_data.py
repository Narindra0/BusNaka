#!/usr/bin/env python3
"""
Script pour migrer les données existantes vers Fly.io
"""
import os
import shutil
from core.database import DATABASE_PATH

def migrate_data():
    """Copie les données locales vers le volume Fly.io si nécessaire"""
    
    # Chemin local des données
    local_db_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'enriched_bus.db')
    
    # Si on est sur Fly.io et que la base de données n'existe pas encore
    if os.path.exists('/data') and not os.path.exists(DATABASE_PATH):
        if os.path.exists(local_db_path):
            print(f"Copie de {local_db_path} vers {DATABASE_PATH}")
            shutil.copy2(local_db_path, DATABASE_PATH)
            print("✅ Migration des données réussie")
        else:
            print("ℹ️  Aucune base de données locale trouvée, création d'une nouvelle base")
            # La base sera créée automatiquement par create_tables()
    else:
        print(f"✅ Base de données déjà présente à {DATABASE_PATH}")

if __name__ == "__main__":
    migrate_data()
