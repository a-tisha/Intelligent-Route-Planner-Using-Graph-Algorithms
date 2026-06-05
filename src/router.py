import networkx as nx
from math import radians, sin, cos, asin, sqrt
from src.graph_loader import time_cost, distance_cost, money_cost, eco_cost

def path_cost(G, path, cost_fn):
    """Accumulates custom metrics edge weights edge-by-edge along an engineered route chain."""
    return sum(cost_fn(G[u][v]) for u, v in zip(path[:-1], path[1:]))

def weight_factory(cost_fn):
    return lambda u, v, attrs: cost_fn(attrs)

def haversine_m(lat1, lon1, lat2, lon2):
    """Calculates spatial straight-line geometries between coordinates to power A* search heuristics."""
    R = 6371000
    dlat = radians(lat2 - lat1)
    dlon = radians(lon2 - lon1)
    a = sin(dlat / 2)**2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2)**2
    return int(2 * R * asin(sqrt(a)))

def astar_heuristic(G, n1, n2):
    """Optimistic travel duration calculator running an 80 km/h baseline velocity profile."""
    out_edges = list(G.out_edges(n1, data=True))
    if not out_edges:
        return 0.0
    e = out_edges[0][2]
    lat1, lon1 = e["lat_u"], e["lon_u"]
    
    # Estimate coordinates of target vertex nodes safely
    dest_edges = list(G.in_edges(n2, data=True))
    if not dest_edges:
        return 0.0
    e2 = dest_edges[0][2]
    lat2, lon2 = e2["lat_v"], e2["lon_v"]
    
    straight_line_meters = haversine_m(lat1, lon1, lat2, lon2)
    max_velocity_mps = 80.0 * 1000 / 3600
    return straight_line_meters / max_velocity_mps

def shortest_path(G, src, dst, objective="time"):
    """Exposes classic Dijkstra and A* search variants wrapped around modular edge metrics."""
    cost_map = {"time": time_cost, "distance": distance_cost, "money": money_cost, "eco": eco_cost}
    cfn = cost_map[objective]
    
    if objective == "time":
        return nx.astar_path(
            G, src, dst, 
            heuristic=lambda n1, n2: astar_heuristic(G, n1, n2), 
            weight=weight_factory(cfn)
        )
    else:
        return nx.shortest_path(G, src, dst, weight=weight_factory(cfn))