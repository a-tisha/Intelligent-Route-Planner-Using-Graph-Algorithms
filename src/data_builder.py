import csv
import os

def write_grid(n=5, spacing_m=300):
    """Synthesizes a 5x5 structural city street graph matrix with speed variants and unique shortcut arcs."""
    os.makedirs("data", exist_ok=True)
    rows = []
    node_id = lambda i, j: f"N{i}_{j}"
    coords = {}
    
    # Map spatial locations mathematically across coordinate blocks
    for i in range(n):
        for j in range(n):
            lat, lon = 12.90 + i * 0.002, 77.50 + j * 0.002
            coords[node_id(i, j)] = (lat, lon)
            
    def add_road(u, v, dist, speed, toll, one_way, road_class):
        lat_u, lon_u = coords[u]
        lat_v, lon_v = coords[v]
        rows.append([u, v, lat_u, lon_u, lat_v, lon_v, dist, speed, toll, one_way, road_class])
        
    for i in range(n):
        for j in range(n):
            if j + 1 < n:
                u, v = node_id(i, j), node_id(i, j + 1)
                add_road(u, v, spacing_m, 40, 0, 0, "residential")
                add_road(v, u, spacing_m, 40, 0, 0, "residential")
            if i + 1 < n:
                u, v = node_id(i, j), node_id(i + 1, j)
                add_road(u, v, spacing_m, 35, 0, 0, "residential")
                add_road(v, u, spacing_m, 35, 0, 0, "residential")
                
    # Add a high-speed primary avenue segment with toll cost factors across Row 2
    for j in range(n - 1):
        u, v = node_id(2, j), node_id(2, j + 1)
        add_road(u, v, spacing_m, 70, 1, 0, "primary")
        add_road(v, u, spacing_m, 70, 1, 0, "primary")
        
    # Inject a direct topological One-Way shortcut segment across specific coordinate vertices
    add_road(node_id(0, 0), node_id(1, 1), spacing_m * 1.4, 50, 0, 1, "link")
    
    with open("data/roads.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["u", "v", "lat_u", "lon_u", "lat_v", "lon_v", "distance_m", "speed_kph", "toll", "one_way", "road_class"])
        writer.writerows(rows)

if __name__ == "__main__":
    write_grid()