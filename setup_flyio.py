#!/usr/bin/env python3
"""
Script d'initialisation automatique pour Fly.io
Crée le volume et initialise la base de données au premier déploiement
"""
import os
import sys
import sqlite3
import shutil
from pathlib import Path

def is_flyio_environment():
    """Détecte si on tourne sur Fly.io"""
    return os.path.exists('/data') and os.environ.get('FLY_APP_NAME')

def setup_data_directory():
    """Crée et configure le dossier /data"""
    data_dir = Path("/data")
    if not data_dir.exists():
        print("📁 Création du dossier /data...")
        try:
            data_dir.mkdir(parents=True, exist_ok=True)
            os.chmod("/data", 0o777)
            print("✅ Dossier /data créé avec succès")
        except Exception as e:
            print(f"❌ Erreur création dossier /data: {e}")
            return False
    else:
        print("✅ Dossier /data déjà présent")
    
    # Test d'écriture
    try:
        test_file = "/data/test_write.tmp"
        with open(test_file, 'w') as f:
            f.write("test")
        os.remove(test_file)
        print("✅ Permissions du dossier /data vérifiées")
        return True
    except Exception as e:
        print(f"❌ Problème de permissions /data: {e}")
        return False

def initialize_database():
    """Initialise la base de données SQLite"""
    db_path = "/data/enriched_bus.db"
    
    if Path(db_path).exists():
        print("✅ Base de données déjà présente")
        return True
    
    print("🗄️ Initialisation de la base de données...")
    
    try:
        # Importer et créer les tables
        from core.database import create_tables
        
        # Forcer le chemin vers /data
        import core.database
        core.database.DATABASE_PATH = db_path
        
        # Créer les tables
        create_tables()
        print("✅ Tables de la base de données créées")
        
        # Migration des données locales
        migrate_local_data(db_path)
        
        return True
        
    except Exception as e:
        print(f"❌ Erreur initialisation base de données: {e}")
        return False

def migrate_local_data(target_db_path):
    """Migre les données locales vers Fly.io"""
    try:
        # Chemin des données locales dans le container
        local_db = "/app/data/enriched_bus.db"
        
        if Path(local_db).exists():
            print(f"📋 Migration des données de {local_db} vers {target_db_path}")
            
            # Backup de la base vide créée par create_tables()
            if Path(target_db_path).exists():
                backup_path = f"{target_db_path}.backup"
                shutil.copy2(target_db_path, backup_path)
            
            # Copier les données locales
            shutil.copy2(local_db, target_db_path)
            print("✅ Données locales migrées avec succès")
            
            # Vérifier la migration
            try:
                conn = sqlite3.connect(target_db_path)
                cursor = conn.cursor()
                cursor.execute("SELECT COUNT(*) FROM enriched_bus_lines")
                count = cursor.fetchone()[0]
                conn.close()
                print(f"📊 {count} lignes de bus trouvées dans la base")
            except Exception as e:
                print(f"⚠️ Erreur vérification migration: {e}")
                # Restaurer le backup si la migration a échoué
                if Path(f"{target_db_path}.backup").exists():
                    shutil.copy2(f"{target_db_path}.backup", target_db_path)
                    print("🔄 Base de données vide restaurée")
        else:
            print("ℹ️ Aucune donnée locale trouvée, base de données vide utilisée")
            
    except Exception as e:
        print(f"⚠️ Erreur migration données: {e}")
        print("ℹ️ Continuation avec base de données vide")

def setup_flyio_environment():
    """Configuration complète de l'environnement Fly.io"""
    print("🚀 Initialisation de l'environnement Fly.io...")
    
    if not is_flyio_environment():
        print("ℹ️ Environnement local détecté, initialisation non nécessaire")
        return True
    
    # 1. Configurer le dossier /data
    if not setup_data_directory():
        return False
    
    # 2. Initialiser la base de données
    if not initialize_database():
        return False
    
    print("🎉 Environnement Fly.io prêt !")
    return True

if __name__ == "__main__":
    success = setup_flyio_environment()
    if not success:
        print("❌ Échec de l'initialisation")
        sys.exit(1)
    else:
        print("✅ Initialisation terminée avec succès")
