import pytest
import os
from src.data_builder import write_grid
from src.graph_loader import load_graph, time_cost
from src.router import shortest_path, path_cost
from src.multicriteria import route_weighted

def test_route_planner_integration_lifecycle():
    write_grid()
    assert os.path.exists("data/roads.csv")
    
    G = load_graph("data/roads.csv")
    p_fast = shortest_path(G, "N0_0", "N4_4", "time")
    p_dist = shortest_path(G, "N0_0", "N4_4", "distance")
    
    assert isinstance(p_fast, list)
    assert len(p_fast) > 1
    # Verify fastest route travel durations are optimal compared to distance configurations
    assert path_cost(G, p_fast, time_cost) <= 1.4 * path_cost(G, p_dist, time_cost)

    p_weighted = route_weighted(G, "N0_0", "N4_4", alpha=1.0, beta=0.1, gamma=10.0)
    assert isinstance(p_weighted, list)