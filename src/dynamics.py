import heapq

def apply_traffic(G, edge_u, edge_v, factor=1.5):
    if G.has_edge(edge_u, edge_v):
        G[edge_u][edge_v]["traffic_factor"] = factor

def close_road(G, edge_u, edge_v):
    if G.has_edge(edge_u, edge_v):
        G.remove_edge(edge_u, edge_v)

def route_with_turn_penalties(G, src, dst, base_cost_fn, turn_penalty_sec=15):
    """Runs a custom State-Space Dijkstra tracking nodes AND orientation to enforce turn penalties."""
    # Heap state structure: (total_cost, current_node, coming_from_node)
    priority_queue = [(0.0, src, None)]
    visited_states = {}
    parent_map = {}
    
    while priority_queue:
        cost, node, prev = heapq.heappop(priority_queue)
        state_key = (node, prev)
        
        if state_key in visited_states and cost >= visited_states[state_key]:
            continue
        visited_states[state_key] = cost
        
        if node == dst:
            path = [node]
            current = (node, prev)
            while current in parent_map:
                node, prev = parent_map[current]
                path.append(node)
            return list(reversed(path))
            
        for _, neighbor, attrs in G.out_edges(node, data=True):
            edge_base_cost = base_cost_fn(attrs)
            penalty = 0.0
            
            # Apply turn penalty if the path changes trajectory direction across grid nodes
            if prev is not None and prev != node:
                penalty = float(turn_penalty_sec)
                
            heapq.heappush(priority_queue, (cost + edge_base_cost + penalty, neighbor, node))
            parent_map[(neighbor, node)] = (node, prev)
            
    raise ValueError("Target vertex node unreachable through network topology boundaries.")