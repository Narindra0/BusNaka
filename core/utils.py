"""
Fonctions utilitaires pour le système de gestion des lignes de bus.

Ce module fournit des fonctions pour la validation des entrées,
la normalisation des données et le formatage de l'affichage.
"""


import re

def normalize_string(text):
    """
    Normalise une chaîne de caractères pour la comparaison.
    Convertit en minuscules et ne garde que les caractères alphanumériques.
    
    Args:
        text (str): La chaîne à normaliser
        
    Returns:
        str: La chaîne normalisée
        
    Example:
        >>> normalize_string("  Gare Centrale  ")
        "garecentrale"
        >>> normalize_string("67 HA")
        "67ha"
    """
    if text is None:
        return ""
    # Convertir en minuscules
    text = text.lower()
    # Remplacer tout ce qui n'est pas lettre ou chiffre par rien
    # (supprime espaces, ponctuation, tirets, etc.)
    return re.sub(r'[\W_]+', '', text)


def validate_non_empty_input(prompt, error_message=None):
    """
    Demande une entrée à l'utilisateur et valide qu'elle n'est pas vide.
    
    Args:
        prompt (str): Le message à afficher
        error_message (str): Message d'erreur personnalisé (optionnel)
        
    Returns:
        str: L'entrée utilisateur validée
        
    Example:
        >>> validate_non_empty_input("Entrez le numéro de bus : ")
        "12"
    """
    if error_message is None:
        error_message = "❌ Ce champ ne peut pas être vide."
        
    while True:
        user_input = input(prompt).strip()
        if user_input:
            return user_input
        print(error_message)


def confirm_action(message="Confirmez-vous cette action ? (O/N) : "):
    """
    Demande une confirmation à l'utilisateur.
    
    Args:
        message (str): Le message de confirmation
        
    Returns:
        bool: True si confirmé, False sinon
        
    Example:
        >>> confirm_action("Voulez-vous supprimer cette ligne ?")
        True
    """
    response = input(message).strip().lower()
    return response in ['o', 'oui', 'y', 'yes']


def display_separator(char="=", length=50):
    """
    Affiche une ligne de séparation.
    
    Args:
        char (str): Le caractère à utiliser
        length (int): La longueur de la ligne
    """
    print(char * length)


def display_title(title):
    """
    Affiche un titre formaté avec des séparateurs.
    
    Args:
        title (str): Le titre à afficher
    """
    print()
    display_separator()
    print(f"[BUS] {title}")
    display_separator()


def format_bus_info(bus_data):
    """
    Formate les informations d'une ligne de bus pour l'affichage.
    
    Args:
        bus_data (tuple): Les données du bus (id, number, route, additional_info)
        
    Returns:
        str: Les informations formatées
    """
    bus_id, number, route, stops = bus_data
    return f"{bus_id}. Bus {number} - {route}"


def parse_stops(stops_string):
    """
    Parse une chaîne d'arrêts séparés par des virgules.
    
    Args:
        stops_string (str): Chaîne d'arrêts séparés par des virgules
        
    Returns:
        list: Liste des arrêts nettoyés
        
    Example:
        >>> parse_stops("Arrêt A, Arrêt B,Arrêt C  ")
        ["Arrêt A", "Arrêt B", "Arrêt C"]
    """
    if not stops_string:
        return []
    return [stop.strip() for stop in stops_string.split(',') if stop.strip()]


def parse_stops_semicolon(stops_string):
    """
    Parse une chaîne d'arrêts séparés par des points-virgules.
    
    Args:
        stops_string (str): Chaîne d'arrêts séparés par des points-virgules
        
    Returns:
        list: Liste des arrêts nettoyés
        
    Example:
        >>> parse_stops_semicolon("Arrêt A; Arrêt B;Arrêt C  ")
        ["Arrêt A", "Arrêt B", "Arrêt C"]
    """
    if not stops_string:
        return []
    return [stop.strip() for stop in stops_string.split(';') if stop.strip()]


def get_all_stops_from_enriched_line(route_forth, route_back):
    """
    Combine les arrêts des itinéraires aller et retour en une liste unique.
    
    Args:
        route_forth (str): Itinéraire aller (arrêts séparés par ;)
        route_back (str): Itinéraire retour (arrêts séparés par ;)
        
    Returns:
        list: Liste combinée des arrêts (sans doublons)
    """
    stops_forth = parse_stops_semicolon(route_forth) if route_forth else []
    stops_back = parse_stops_semicolon(route_back) if route_back else []
    
    # Combiner et préserver l'ordre (forth d'abord, puis back sans doublons)
    all_stops = []
    seen = set()
    
    for stop in stops_forth + stops_back:
        stop_norm = normalize_string(stop)
        if stop_norm not in seen:
            all_stops.append(stop)
            seen.add(stop_norm)
    
    return all_stops


def generate_reverse_route(route_forth):
    """
    Génère automatiquement l'itinéraire retour en inversant l'itinéraire aller.
    
    Args:
        route_forth (str): Itinéraire aller (arrêts séparés par ;)
        
    Returns:
        str: Itinéraire retour (arrêts dans l'ordre inverse, séparés par ;)
        
    Example:
        >>> generate_reverse_route("A; B; C")
        "C; B; A"
    """
    if not route_forth:
        return ""
    
    stops = parse_stops_semicolon(route_forth)
    reversed_stops = stops[::-1]  # Inverser la liste
    
    return "; ".join(reversed_stops)


def validate_numeric_input(prompt, error_message="❌ Veuillez entrer un nombre valide."):
    """
    Demande un nombre à l'utilisateur et valide l'entrée.
    
    Args:
        prompt (str): Le message à afficher
        error_message (str): Message d'erreur personnalisé
        
    Returns:
        int: Le nombre validé
    """
    while True:
        try:
            user_input = input(prompt).strip()
            return int(user_input)
        except ValueError:
            print(error_message)
