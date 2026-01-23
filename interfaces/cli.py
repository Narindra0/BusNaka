"""Interface en ligne de commande"""
from core import database, services, utils

def afficher_menu():
    """Affiche le menu principal"""
    print("\n" + "="*50)
    print("🚌 SYSTÈME DE GESTION DES LIGNES DE BUS")
    print("="*50)
    print("1. 🔍 Trouver un itinéraire")
    print("2. 📋 Afficher toutes les lignes")
    print("3. 🎯 Trouver bus par arrêt")
    print("0. 🚪 Quitter")
    print("="*50)

def trouver_itineraire():
    """Recherche un itinéraire"""
    print("\n🔍 Recherche d'itinéraire")
    print("-" * 50)
    
    start = input("Point de départ : ").strip()
    end = input("Point d'arrivée : ").strip()
    
    if not start or not end:
        print("❌ Veuillez remplir les deux champs")
        return
    
    # Recherche directe
    direct_matches = services.RouteService.find_direct_route(start, end)
    
    if direct_matches:
        print(f"\n✅ {len(direct_matches)} Bus direct(s) trouvé(s) :")
        for direct in direct_matches:
            coop = f" ({direct['cooperative']})" if direct['cooperative'] else ""
            print(f"  - Ligne {direct['line_name']}{coop}")
    else:
        print("\nℹ️  Aucun bus direct. Recherche avec correspondance...")
        transfer = services.RouteService.find_route_with_transfer(start, end)
        
        if transfer:
            bus1 = transfer['bus1']
            bus2 = transfer['bus2']
            print(f"\n✅ Itinéraire avec correspondance :")
            print(f"   1. Bus {bus1['line_name']} de {bus1['from']} à {bus1['to']}")
            print(f"   2. Bus {bus2['line_name']} de {bus2['from']} à {bus2['to']}")
        else:
            print("❌ Aucun itinéraire trouvé")

def afficher_toutes_lignes():
    """Affiche toutes les lignes de bus"""
    print("\n📋 Liste des lignes de bus")
    print("-" * 50)
    
    buses = database.get_all_buses()
    
    if not buses:
        print("ℹ️  Aucune ligne enregistrée")
        return
    
    for bus in buses:
        _, line_name, cooperative, _, _, _, _, _ = bus
        coop = f" - {cooperative}" if cooperative else ""
        print(f"  🚌 Ligne {line_name}{coop}")

def trouver_par_arret():
    """Trouve les bus passant par un arrêt"""
    print("\n🎯 Trouver bus par arrêt")
    print("-" * 50)
    
    arret = input("Nom de l'arrêt : ").strip()
    
    if not arret:
        print("❌ Veuillez entrer un arrêt")
        return
    
    buses = database.search_buses_by_stop(arret)
    
    if not buses:
        print(f"❌ Aucun bus trouvé à l'arrêt '{arret}'")
        return
    
    print(f"\n✅ Bus passant par '{arret}' :")
    for bus in buses:
        _, line_name, cooperative, _, _, _, _, _ = bus
        coop = f" - {cooperative}" if cooperative else ""
        print(f"  🚌 Ligne {line_name}{coop}")

def run():
    """Lance l'interface CLI"""
    # Initialiser la base de données
    database.create_tables()
    
    while True:
        afficher_menu()
        choix = input("\nVotre choix : ").strip()
        
        if choix == '1':
            trouver_itineraire()
        elif choix == '2':
            afficher_toutes_lignes()
        elif choix == '3':
            trouver_par_arret()
        elif choix == '0':
            print("\n👋 Au revoir !")
            break
        else:
            print("❌ Choix invalide")
