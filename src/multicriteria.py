import networkx as nx
from src.graph_loader import time_cost, distance_cost, money_cost

def weighted_cost(attrs, alpha=1.0, beta=0.2, gamma=5.0):
    """Fuses multi-layered priorities linearly into unified composite objective scores."""
    return alpha * time_cost(attrs) + beta * (distance_cost(attrs) / 1000.0) + gamma * money_cost(attrs)

def route_weighted(G, src, dst, alpha=1.0, beta=0.2, gamma=5.0):
    w_fn = lambda u, v, attrs: weighted_cost(attrs, alpha, beta, gamma)
    return nx.shortest_path(G, src, dst, weight=w_fn)

def pareto_routes(G, src, dst, k_limit=6):
    """Extracts non-dominated optimal choices from k-shortest candidate sequences."""
    w_time = lambda u, v, attrs: time_cost(attrs)
    candidate_paths = list(nx.shortest_simple_paths(G, src, dst, weight=w_time))[:k_limit]
    
    scored_profiles = []
    for path in candidate_paths:
        t = sum(time_cost(G[u][v]) for u, v in zip(path[:-1], path[1:]))
        d = sum(distance_cost(G[u][v]) for u, v in zip(path[:-1], path[1:]))
        m = sum(money_cost(G[u][v]) for u, v in zip(path[:-1], path[1:]))
        scored_profiles.append((path, (t, d, m)))
        
    pareto_front = []
    for path, metrics in scored_profiles:
        dominated = False
        for alternative_path, alt_metrics in scored_profiles:
            if alternative_path == path:
                continue
            # Check for multi-objective vector dominance properties
            if all(am <= m for am, m in zip(alt_metrics, metrics)) and any(am < m for am, m in zip(alt_metrics, metrics)):
                dominated = True
                break
        if not dominated:
            pareto_front.append((path, metrics))
            
    return pareto_front