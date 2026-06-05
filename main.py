import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from src.data_builder import write_grid
from src.graph_loader import load_graph, time_cost
from src.router import shortest_path, path_cost
from src.multicriteria import route_weighted, pareto_routes
from src.dynamics import apply_traffic, close_road

app = FastAPI(title="Intelligent Route Planner Graph Network Gateway")

GRAPH_CORE = None

@app.on_event("startup")
def verify_and_cache_topologies():
    global GRAPH_CORE
    if not os.path.exists("data/roads.csv"):
        print("📁 DATA LAKE NOT FOUND. GENERATING SYNTHETIC CITY MAPS...")
        write_grid()
    GRAPH_CORE = load_graph("data/roads.csv")
    print("🗺️ SPATIAL ADJACENCY MATRIX BUFFER COMPILED SUCCESSFULLY.")

class RoutingRequest(BaseModel):
    src: str
    dst: str
    objective: str = "time"  # time | distance | money | eco | weighted
    alpha: float = 1.0
    beta: float = 0.2
    gamma: float = 5.0
    traffic_incidents: list[list[str]] = [] # Explicit structural pairing formatting blocks
    road_closures: list[list[str]] = []

def generate_geojson_features(G, path):
    coordinates = []
    for u, v in zip(path[:-1], path[1:]):
        e = G[u][v]
        coordinates.append([e["lon_u"], e["lat_u"]])
    last_edge = G[path[-2]][path[-1]]
    coordinates.append([last_edge["lon_v"], last_edge["lat_v"]])
    return {"type": "Feature", "geometry": {"type": "LineString", "coordinates": coordinates}}

@app.post("/route")
def calculate_optimal_route(req: RoutingRequest):
    global GRAPH_CORE
    if GRAPH_CORE is None:
        raise HTTPException(status_code=503, detail="Topological memory maps booting.")
        
    # Execute transactional path modeling calculations safely on copy scopes
    H = GRAPH_CORE.copy()
    
    for segment in req.traffic_incidents:
        if len(segment) == 2:
            apply_traffic(H, segment[0], segment[1], factor=2.0)
            
    for segment in req.road_closures:
        if len(segment) == 2:
            try:
                close_road(H, segment[0], segment[1])
            except:
                pass
                
    try:
        if req.objective == "weighted":
            path = route_weighted(H, req.src, req.dst, req.alpha, req.beta, req.gamma)
        else:
            path = shortest_path(H, req.src, req.dst, req.objective)
            
        duration = path_cost(H, path, time_cost)
        geojson = generate_geojson_features(H, path)
        
        return {"route_sequence": path, "eta_seconds": round(duration, 2), "spatial_geojson": geojson}
    except Exception as error:
        raise HTTPException(status_code=400, detail=f"Routing failure vector link parameters: {str(error)}")

@app.get("/alternatives")
def get_pareto_alternatives(src: str, dst: str, limit: int = 4):
    try:
        pareto_set = pareto_routes(GRAPH_CORE, src, dst, k_limit=8)
        output = []
        for path, (t, d, m) in pareto_set[:limit]:
            output.append({"path_sequence": path, "duration_sec": round(t, 2), "distance_m": round(d, 2), "toll_gates_passed": int(m)})
        return output
    except Exception as error:
        raise HTTPException(status_code=400, detail=str(error))