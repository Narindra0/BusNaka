"""Routes API Flask"""
from flask import jsonify, request
from core import database, services, utils

def setup_routes(app):
    """Configure toutes les routes de l'API"""
    
    @app.route('/api/buses', methods=['GET'])
    def get_buses():
        """Récupère toutes les lignes de bus"""
        try:
            buses = database.get_all_buses()
            result = []
            
            for bus in buses:
                bus_id, line_name, cooperative, route_forth, route_back, c_top, c_mid, c_bot = bus
                
                # Préparer les données dérivées pour le frontend
                stops_forth = utils.parse_stops_semicolon(route_forth) if route_forth else []
                stops_back = utils.parse_stops_semicolon(route_back) if route_back else []
                
                # Le frontend attend 'stops' et 'route' pour l'affichage carte
                display_stops = stops_forth if stops_forth else []
                display_route = f"{display_stops[0]} - {display_stops[-1]}" if len(display_stops) >= 2 else (display_stops[0] if display_stops else "Itinéraire inconnu")

                result.append({
                    'id': bus_id,
                    'number': line_name,
                    'cooperative': cooperative,
                    'route_forth': stops_forth,
                    'route_back': stops_back,
                    'stops': display_stops,  # Champ requis par le frontend
                    'route': display_route,  # Champ requis par le frontend
                    'color_top': c_top,
                    'color_middle': c_mid,
                    'color_bottom': c_bot
                })
            
            return jsonify(result)
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/search', methods=['POST'])
    def search_route():
        """Recherche un itinéraire"""
        try:
            data = request.json
            start = data.get('start')
            end = data.get('end')
            
            if not start or not end:
                return jsonify({'error': 'start et end requis'}), 400
            
            # Recherche Optimisée par Graphe (remplace tout)
            routes = services.RouteService.find_optimal_route(start, end)
            
            if routes:
                return jsonify({
                    'type': 'complex_route',
                    'routes': routes
                })
            
            return jsonify({'type': 'none'}), 404
            
            return jsonify({'type': 'none'}), 404
            
        except Exception as e:
            import traceback
            traceback.print_exc() # Print to server console for user to see
            return jsonify({'error': str(e), 'details': traceback.format_exc()}), 500
    
    @app.route('/api/bus', methods=['POST'])
    def add_bus():
        """Ajoute/met à jour une ligne de bus"""
        try:
            data = request.json
            line_name = data.get('number')
            cooperative = data.get('cooperative', '')
            route_forth = data.get('route_forth', '')
            route_back = data.get('route_back', '')
            color_top = data.get('color_top')
            color_middle = data.get('color_middle')
            color_bottom = data.get('color_bottom')
            
            if not line_name or not route_forth:
                return jsonify({'error': 'Numéro et itinéraire aller requis'}), 400
            
            # Générer retour si absent
            if not route_back:
                route_back = utils.generate_reverse_route(route_forth)
            
            success = database.upsert_bus(
                line_name, cooperative, route_forth, route_back,
                color_top, color_middle, color_bottom
            )
            
            if success:
                return jsonify({
                    'success': True,
                    'message': f'Ligne {line_name} enregistrée'
                })
            else:
                return jsonify({'error': 'Échec enregistrement'}), 500
                
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/bus/<line_name>', methods=['DELETE'])
    def delete_bus_route(line_name):
        """Supprime une ligne de bus"""
        try:
            success = database.delete_bus(line_name)
            
            if success:
                return jsonify({
                    'success': True,
                    'message': f'Ligne {line_name} supprimée'
                })
            else:
                return jsonify({'error': 'Ligne non trouvée'}), 404
                
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/stops', methods=['GET'])
    def get_stops():
        """Récupère tous les arrêts uniques"""
        try:
            buses = database.get_all_buses()
            stops_set = set()
            
            for bus in buses:
                _, _, _, route_forth, route_back, _, _, _ = bus
                
                if route_forth:
                    for stop in utils.parse_stops_semicolon(route_forth):
                        stops_set.add(stop.strip())
                
                if route_back:
                    for stop in utils.parse_stops_semicolon(route_back):
                        stops_set.add(stop.strip())
            
            return jsonify(sorted(list(stops_set)))
        except Exception as e:
            return jsonify({'error': str(e)}), 500
