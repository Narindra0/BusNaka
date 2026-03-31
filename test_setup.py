#!/usr/bin/env python3
"""
Script de test pour l'initialisation Fly.io en environnement local
"""
import os
import sys
import tempfile
import shutil
from pathlib import Path

def test_setup_flyio():
    """Test le script d'initialisation dans un environnement simulé"""
    print("🧪 Test de l'initialisation Fly.io...")
    
    # Créer un dossier temporaire pour simuler /data
    with tempfile.TemporaryDirectory() as temp_dir:
        fake_data_dir = Path(temp_dir) / "data"
        fake_data_dir.mkdir()
        
        # Sauvegarder l'environnement original
        original_env = os.environ.copy()
        original_path = os.getcwd()
        
        try:
            # Simuler l'environnement Fly.io
            os.environ['FLY_APP_NAME'] = 'busnaka-test'
            
            # Créer un lien symbolique pour simuler /data
            if os.name == 'nt':  # Windows
                # Sur Windows, on utilise une variable d'environnement
                os.environ['DATA_DIR'] = str(fake_data_dir)
            else:  # Linux/Mac
                os.symlink(fake_data_dir, '/tmp/fly_data')
                os.environ['DATA_DIR'] = '/tmp/fly_data'
            
            # Modifier le script pour utiliser notre dossier de test
            test_script = Path("test_setup_modified.py")
            
            # Lire le script original et le modifier pour le test
            with open("setup_flyio.py", 'r') as f:
                script_content = f.read()
            
            # Remplacer /data par notre dossier de test
            modified_content = script_content.replace('"/data"', f'"{os.environ["DATA_DIR"]}"')
            
            with open(test_script, 'w') as f:
                f.write(modified_content)
            
            # Exécuter le script modifié
            print("🔧 Exécution du script modifié...")
            result = os.system(f"{sys.executable} {test_script}")
            
            if result == 0:
                print("✅ Test réussi !")
                
                # Vérifier que les fichiers ont été créés
                db_file = fake_data_dir / "enriched_bus.db"
                if db_file.exists():
                    print("✅ Base de données créée")
                    print(f"📊 Taille : {db_file.stat().st_size} bytes")
                else:
                    print("❌ Base de données non créée")
            else:
                print("❌ Test échoué")
            
            # Nettoyer
            if test_script.exists():
                test_script.unlink()
                
        except Exception as e:
            print(f"❌ Erreur pendant le test: {e}")
        finally:
            # Restaurer l'environnement
            os.environ.clear()
            os.environ.update(original_env)

if __name__ == "__main__":
    test_setup_flyio()
