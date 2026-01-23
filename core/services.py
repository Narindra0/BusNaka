"""
Services métier partagés entre CLI et Web.
Contient toute la logique de recherche d'itinéraires.
"""
from core import database, utils, graph

# Singleton instance
_graph_service = None

def get_graph_service():
    global _graph_service
    if _graph_service is None:
        _graph_service = graph.TransportGraph()
        _graph_service.build_graph()
    return _graph_service

class RouteService:
    """Service pour la recherche d'itinéraires"""

    @staticmethod
    def find_optimal_route(start, end):
        """Utilise le graphe pour trouver les meilleurs itinéraires"""
        g = get_graph_service()
        # Rebuild graph if needed or assume static for now (better to rebuild if data changes)
        # For perf, keep static until restart.
        return g.find_shortest_paths(start, end)
    
    @staticmethod
    def find_direct_route(start_stop, end_stop):
        """
        Trouve une ligne de bus directe entre deux arrêts.
        Classé par nombre d'arrêts (plus court d'abord).
        
        Returns:
            list of dicts sorted by 'stops_count'
        """
        buses = database.get_all_buses()
        
        start_norm = utils.normalize_string(start_stop)
        end_norm = utils.normalize_string(end_stop)
        
        matches = []
        
        for bus in buses:
            bus_id, line_name, cooperative, route_forth, route_back, c_top, c_mid, c_bot = bus
            
            # Vérifier itinéraire aller
            if route_forth:
                stops_forth = utils.parse_stops_semicolon(route_forth)
                stops_forth_norm = [utils.normalize_string(s) for s in stops_forth]
                
                if start_norm in stops_forth_norm and end_norm in stops_forth_norm:
                    idx_start = stops_forth_norm.index(start_norm)
                    idx_end = stops_forth_norm.index(end_norm)
                    
                    if idx_start != idx_end: # Si direction correcte implicite ou bidirectionnel
                        # Check direction logic if needed. Assuming 'forth' implies order matters?
                        # If simple check:
                        stop_count = abs(idx_end - idx_start)
                        
                        matches.append({
                            'line_name': line_name,
                            'cooperative': cooperative,
                            'color_top': c_top,
                            'color_middle': c_mid,
                            'color_bottom': c_bot,
                            'direction': 'forth',
                            'stops_count': stop_count
                        })
                        continue 
            
            # Vérifier itinéraire retour
            if route_back:
                stops_back = utils.parse_stops_semicolon(route_back)
                stops_back_norm = [utils.normalize_string(s) for s in stops_back]
                
                if start_norm in stops_back_norm and end_norm in stops_back_norm:
                    idx_start = stops_back_norm.index(start_norm)
                    idx_end = stops_back_norm.index(end_norm)
                    
                    if idx_start != idx_end:
                        stop_count = abs(idx_end - idx_start)
                        
                        matches.append({
                            'line_name': line_name,
                            'cooperative': cooperative,
                            'color_top': c_top,
                            'color_middle': c_mid,
                            'color_bottom': c_bot,
                            'direction': 'back',
                            'stops_count': stop_count
                        })
        
        # Trier par nombre d'arrêts croissant
        if matches:
            matches.sort(key=lambda x: x['stops_count'])
            
        return matches if matches else None
    
    @staticmethod
    def find_route_with_transfer(start_stop, end_stop):
        """
        Trouve des itinéraires avec correspondance.
        
        Returns:
            list of dicts {bus1, transfer_stop, bus2, total_stops} sorted by score
        """
        buses = database.get_all_buses()
        
        start_norm = utils.normalize_string(start_stop)
        end_norm = utils.normalize_string(end_stop)
        
        possible_transfers = []
        
        # Pour chaque bus contenant le départ
        for bus_a in buses:
            _, line_a, coop_a, route_forth_a, route_back_a, c_t_a, c_m_a, c_b_a = bus_a
            
            stops_a = utils.get_all_stops_from_enriched_line(route_forth_a, route_back_a)
            stops_a_norm = [utils.normalize_string(s) for s in stops_a]
            
            if start_norm not in stops_a_norm:
                continue
            
            if end_norm in stops_a_norm:
                continue # Direct route usually preferred, handled by other method
            
            # Pour chaque bus contenant l'arrivée
            for bus_b in buses:
                _, line_b, coop_b, route_forth_b, route_back_b, c_t_b, c_m_b, c_b_b = bus_b
                
                if line_a == line_b:
                    continue
                
                stops_b = utils.get_all_stops_from_enriched_line(route_forth_b, route_back_b)
                stops_b_norm = [utils.normalize_string(s) for s in stops_b]
                
                if end_norm not in stops_b_norm:
                    continue
                
                # Trouver arrêts communs
                common_set = set(stops_a_norm) & set(stops_b_norm)
                
                # Keep track of best transfer for this specific bus pair to avoid duplicates
                best_transfer_for_pair = None
                
                for common_norm in common_set:
                    # Retrieve original name
                    common_original = next(s for s in stops_a if utils.normalize_string(s) == common_norm)
                    
                    # Calculate simplified score
                    count_a = 0
                    try:
                        idx_start_a = stops_a_norm.index(start_norm)
                        idx_trans_a = stops_a_norm.index(common_norm)
                        count_a = abs(idx_trans_a - idx_start_a)
                    except:
                        count_a = 10 
                        
                    count_b = 0
                    try:
                        idx_trans_b = stops_b_norm.index(common_norm)
                        idx_end_b = stops_b_norm.index(end_norm)
                        count_b = abs(idx_end_b - idx_trans_b)
                    except:
                        count_b = 10
                        
                    total_stops = count_a + count_b
                    
                    # Store candidate
                    candidate = {
                        'bus1': {
                            'line_name': line_a,
                            'cooperative': coop_a,
                            'from': start_stop,
                            'to': common_original,
                            'color_top': c_t_a,
                            'color_middle': c_m_a,
                            'color_bottom': c_b_a
                        },
                        'bus2': {
                            'line_name': line_b,
                            'cooperative': coop_b,
                            'from': common_original,
                            'to': end_stop,
                            'color_top': c_t_b,
                            'color_middle': c_m_b,
                            'color_bottom': c_b_b
                        },
                        'transfer_stop': common_original,
                        'total_stops': total_stops
                    }
                    
                    # Update best for this pair logic
                    if best_transfer_for_pair is None or total_stops < best_transfer_for_pair['total_stops']:
                        best_transfer_for_pair = candidate
                
                if best_transfer_for_pair:
                    possible_transfers.append(best_transfer_for_pair)
        
        if possible_transfers:
            # Sort by total stops
            possible_transfers.sort(key=lambda x: x['total_stops'])
            # Return unique best options
            return possible_transfers[:5]
            
        return None
