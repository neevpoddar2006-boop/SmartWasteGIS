
import geopandas as gpd
import networkx as nx
import pandas as pd

from pyproj import Transformer
from shapely.geometry import LineString
from shapely.ops import substring

# -----------------------------------
# 1. LOAD PROJECT DATA
# -----------------------------------

print("Loading project data...")

G = nx.read_graphml("data/raw/yelahanka_roads.graphml")

roads = gpd.read_file(
    "data/processed/yelahanka_roads_projected.gpkg"
)

points = gpd.read_file(
    "data/processed/collection_points_clean_105_relocated.gpkg"
)

demands_df = pd.read_csv(
    "data/processed/collection_demands.csv"
)

DEPOT = "DWCC_155"
NUM_TRUCKS = 3
CAPACITY = 1000

transformer = Transformer.from_crs(
    "EPSG:4326",
    "EPSG:32643",
    always_xy=True
)

# -----------------------------------
# 2. RECREATE BASELINE ASSIGNMENT
# -----------------------------------

print("Creating baseline truck assignments...")

stops = demands_df.sort_values(
    "point_id"
).to_dict("records")

routes = [[] for _ in range(NUM_TRUCKS)]
loads = [0] * NUM_TRUCKS

truck = 0

for stop in stops:

    demand = int(stop["demand_kg"])
    assigned = False

    for offset in range(NUM_TRUCKS):

        candidate = (truck + offset) % NUM_TRUCKS

        if loads[candidate] + demand <= CAPACITY:

            routes[candidate].append(stop)
            loads[candidate] += demand
            truck = (candidate + 1) % NUM_TRUCKS
            assigned = True
            break

    if not assigned:
        raise ValueError("No truck has sufficient capacity.")

# -----------------------------------
# 3. INDEX ROAD GEOMETRIES
# -----------------------------------

print("Indexing road geometries...")

road_lookup = {}

for road in roads.itertuples():

    key = (
        frozenset([str(road.u), str(road.v)]),
        round(float(road.length), 3)
    )

    road_lookup[key] = road.geometry

# -----------------------------------
# 4. ASSOCIATE POINTS WITH ROADS
# -----------------------------------

edge_points = {}

for point in points.itertuples():

    road_match = roads[
        (
            (
                (roads.u.astype(str) == str(point.u)) &
                (roads.v.astype(str) == str(point.v))
            ) |
            (
                (roads.u.astype(str) == str(point.v)) &
                (roads.v.astype(str) == str(point.u))
            )
        ) &
        (roads.key.astype(int) == int(point.key))
    ].iloc[0]

    key = (
        frozenset([str(point.u), str(point.v)]),
        round(float(road_match["length"]), 3)
    )

    edge_points.setdefault(key, []).append(
        (str(point.point_id), point.geometry)
    )

# -----------------------------------
# 5. BUILD DIRECTED ROAD GRAPH
# -----------------------------------

print("Building directed road graph...")

H = nx.MultiDiGraph()
H.add_nodes_from(G.nodes(data=True))

missing_edges = 0

for u, v, k, data in G.edges(keys=True, data=True):

    edge_key = (
        frozenset([str(u), str(v)]),
        round(float(data["length"]), 3)
    )

    line = road_lookup.get(edge_key)

    if line is None:
        missing_edges += 1
        continue

    ux, uy = transformer.transform(
        float(G.nodes[u]["x"]),
        float(G.nodes[u]["y"])
    )

    start = line.coords[0]
    end = line.coords[-1]

    start_dist = (
        (start[0] - ux)**2 +
        (start[1] - uy)**2
    )**0.5

    end_dist = (
        (end[0] - ux)**2 +
        (end[1] - uy)**2
    )**0.5

    if start_dist <= end_dist:
        directed_line = line
    else:
        directed_line = LineString(
            list(line.coords)[::-1]
        )

    road_stops = []

    for point_id, geometry in edge_points.get(edge_key, []):

        position = directed_line.project(geometry)

        position = max(
            0,
            min(directed_line.length, position)
        )

        road_stops.append((position, point_id))

    road_stops.sort(key=lambda x: x[0])

    chain = [(0, str(u))]

    for position, point_id in road_stops:
        chain.append((position, point_id))

    chain.append((directed_line.length, str(v)))

    edge_length = float(data["length"])

    for i in range(len(chain) - 1):

        d1, n1 = chain[i]
        d2, n2 = chain[i + 1]

        if n1 == n2 or d2 <= d1:
            continue

        segment = substring(
            directed_line,
            d1,
            d2
        )

        weight = (
            (d2 - d1) /
            directed_line.length *
            edge_length
        )

        H.add_edge(
            n1,
            n2,
            weight=weight,
            geometry=segment
        )

# -----------------------------------
# 6. RECONSTRUCT BASELINE ROUTES
# -----------------------------------

print("Reconstructing baseline routes...")

route_features = []

for i, route in enumerate(routes):

    if not route:
        continue

    truck_id = i + 1

    sequence = [DEPOT] + [
        stop["point_id"] for stop in route
    ] + [DEPOT]

    coordinates = []
    total_distance = 0

    for j in range(len(sequence) - 1):

        source = sequence[j]
        destination = sequence[j + 1]

        path = nx.shortest_path(
            H,
            source,
            destination,
            weight="weight"
        )

        for k in range(len(path) - 1):

            u = path[k]
            v = path[k + 1]

            edge_data = min(
                H[u][v].values(),
                key=lambda item: item["weight"]
            )

            segment = edge_data["geometry"]
            coords = list(segment.coords)

            if coordinates and coordinates[-1] == coords[0]:
                coordinates.extend(coords[1:])
            else:
                coordinates.extend(coords)

            total_distance += edge_data["weight"]

    route_line = LineString(coordinates)

    route_features.append({
        "truck_id": truck_id,
        "stop_count": len(route),
        "waste_kg": loads[i],
        "route_distance_m": round(total_distance, 2),
        "geometry": route_line
    })

    print(
        f"Truck {truck_id}: "
        f"{len(route)} stops, "
        f"{loads[i]} kg, "
        f"{total_distance / 1000:.2f} km"
    )

# -----------------------------------
# 7. SAVE BASELINE ROUTE GEOMETRIES
# -----------------------------------

route_gdf = gpd.GeoDataFrame(
    route_features,
    geometry="geometry",
    crs="EPSG:32643"
)

route_gdf.to_file(
    "data/processed/baseline_routes.gpkg",
    driver="GPKG"
)

print("\nBASELINE GEOMETRY BUILD COMPLETE")
print("--------------------------------")
print("Active truck routes:", len(route_gdf))
print("Missing road geometries:", missing_edges)
print(
    "Total baseline distance:",
    round(route_gdf["route_distance_m"].sum() / 1000, 2),
    "km"
)
print("Saved: data/processed/baseline_routes.gpkg")
