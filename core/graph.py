"""
Module pour la gestion du graphe de transport et l'algorithme de Dijkstra.
"""
import heapq
from core import database, utils

class TransportGraph:
    def __init__(self):
        self.adj = {} # {stop_name: [(neighbor, line_info, cost), ...]}
        self.buses_info = {} # {line_name: {color_top...}} pour enrichir les résultats
        
    def build_graph(self):
        """Construit le graphe à partir de la base de données"""
        buses = database.get_all_buses()
        self.adj = {}
        self.buses_info = {}
        
        for bus in buses:
            bus_id, line_name, cooperative, route_forth, route_back, c_top, c_mid, c_bot = bus
            
            # Stocker les infos visuelles
            self.buses_info[line_name] = {
                'line_name': line_name,
                'cooperative': cooperative,
                'color_top': c_top,
                'color_middle': c_mid,
                'color_bottom': c_bot
            }
            
            # Traiter l'aller
            if route_forth:
                stops = utils.parse_stops_semicolon(route_forth)
                self._add_route_segments(stops, line_name)
                
            # Traiter le retour
            if route_back:
                stops = utils.parse_stops_semicolon(route_back)
                self._add_route_segments(stops, line_name)
    
    def _add_route_segments(self, stops, line_name):
        """Ajoute les segments d'une ligne au graphe"""
        stops_norm = [utils.normalize_string(s) for s in stops]
        
        # Pour chaque arrêt, ajouter un lien vers le suivant
        for i in range(len(stops_norm) - 1):
            u_norm = stops_norm[i]
            v_norm = stops_norm[i+1]
            u_orig = stops[i]
            v_orig = stops[i+1]
            
            if u_norm not in self.adj:
                self.adj[u_norm] = []
            
            # Coût de base = 1 par arrêt
            # On stocke aussi le nom d'origine pour l'affichage
            self.adj[u_norm].append({
                'to_node': v_norm,
                'to_name': v_orig,
                'line': line_name,
                'cost': 1
            })

    def find_shortest_paths(self, start_stop, end_stop, limit=5):
        """
        Algorithme de Dijkstra modifié pour pénaliser les correspondances.
        Retourne les N meilleurs chemins.
        """
        start_norm = utils.normalize_string(start_stop)
        end_norm = utils.normalize_string(end_stop)
        
        if start_norm not in self.adj:
            return None
            
        # Priority Queue: (cost, push_count, current_node, last_line, path_history)
        # push_count is a tie-breaker to avoid comparing path_history (which contains dicts)
        push_count = 0
        pq = [(0, push_count, start_norm, None, [{'stop': start_stop, 'line': None}])]
        
        visited_states = {} # (node, last_line) -> min_cost
        
        solutions = []
        
        iterations = 0
        MAX_ITERATIONS = 20000 # Sécurité anti-boucle infinie
        
        print(f"[DEBUG] Starting Dijkstra from {start_stop} to {end_stop}")
        
        while pq:
            iterations += 1
            if iterations > MAX_ITERATIONS:
                print(f"[WARN] Dijkstra exceeded {MAX_ITERATIONS} iterations. Stop.")
                break
                
            cost, _, u, last_line, path = heapq.heappop(pq)
            
            # Si on a atteint la destination
            if u == end_norm:
                solutions.append((cost, path))
                if len(solutions) >= limit:
                    break
                continue
            
            # Gestion état visité pour éviter boucles et redondance excessive
            state = (u, last_line)
            if state in visited_states and visited_states[state] <= cost: # Changed < to <= to be stricter
                continue
            visited_states[state] = cost
            
            if u in self.adj:
                for edge in self.adj[u]:
                    v_norm = edge['to_node']
                    v_name = edge['to_name']
                    line = edge['line']
                    edge_cost = edge['cost']
                    
                    new_cost = cost + edge_cost
                    
                    # Pénalité de correspondance
                    if last_line is not None and line != last_line:
                        new_cost += 15 # Coût équivalent à 15 arrêts
                        
                    # Ajouter au chemin
                    new_path = list(path)
                    new_path.append({'stop': v_name, 'line': line})
                    
                    push_count += 1
                    heapq.heappush(pq, (new_cost, push_count, v_norm, line, new_path))
        
        print(f"[DEBUG] Dijkstra finished in {iterations} iterations. Found {len(solutions)} paths.")
        return self._format_solutions(solutions)

    def _format_solutions(self, solutions):
        """Transforme les chemins bruts en segments de lignes (Legs)"""
        formatted_results = []
        
        for total_cost, path in solutions:
            legs = []
            
            if len(path) < 2:
                continue
                
            current_leg = None
            
            # On parcourt le chemin (ignorer le premier point qui est le départ sans ligne)
            for i in range(1, len(path)):
                stop_info = path[i]
                stop_name = stop_info['stop']
                line = stop_info['line']
                
                # Si c'est le début ou changement de ligne
                if current_leg is None or current_leg['line_name'] != line:
                    
                    # Finir l'ancienne leg si elle existe
                    if current_leg:
                        current_leg['to'] = path[i-1]['stop'] # Le stop précédent était la fin
                        legs.append(current_leg)
                    
                    # Nouvelle leg
                    bus_details = self.buses_info.get(line, {})
                    current_leg = {
                        'line_name': line,
                        'busNumber': line, # Frontend compat
                        'cooperative': bus_details.get('cooperative'),
                        'color_top': bus_details.get('color_top'),
                        'color_middle': bus_details.get('color_middle'),
                        'color_bottom': bus_details.get('color_bottom'),
                        'from': path[i-1]['stop'], # Le stop précédent est le départ
                        'stops_count': 0
                    }
                
                # Dans tous les cas, on incrémente le compteur
                current_leg['stops_count'] += 1
            
            # Ajouter la dernière leg
            if current_leg:
                current_leg['to'] = path[-1]['stop']
                legs.append(current_leg)
                
            formatted_results.append({
                'total_stops': sum(l['stops_count'] for l in legs), # Vrai nombre d'arrêts physiques
                'score': total_cost, # Score incluant pénalités
                'legs': legs
            })
            
        return formatted_results
