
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

G = nx.read_graphml(
    "data/raw/yelahanka_roads.graphml"
)

roads = gpd.read_file(
    "data/processed/yelahanka_roads_projected.gpkg"
)

points = gpd.read_file(
    "data/processed/collection_points_clean_105_relocated.gpkg"
)

routes = pd.read_csv(
    "data/processed/cvrp_routes.csv"
)

transformer = Transformer.from_crs(
    "EPSG:4326",
    "EPSG:32643",
    always_xy=True
)

# -----------------------------------
# 2. INDEX ROAD GEOMETRIES
# -----------------------------------

road_lookup = {}

for road in roads.itertuples():

    key = (
        frozenset([str(road.u), str(road.v)]),
        round(float(road.length), 3)
    )

    road_lookup[key] = road.geometry

# -----------------------------------
# 3. ASSOCIATE POINTS WITH ROADS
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
# 4. BUILD GRAPH WITH ROAD GEOMETRIES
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

    # Orient geometry in graph direction
    if start_dist <= end_dist:
        directed_line = line
    else:
        directed_line = LineString(
            list(line.coords)[::-1]
        )

    # Find collection points on this road
    stops = []

    for point_id, geometry in edge_points.get(edge_key, []):

        position = directed_line.project(geometry)

        position = max(
            0,
            min(directed_line.length, position)
        )

        stops.append((position, point_id))

    stops.sort(key=lambda x: x[0])

    chain = [(0, str(u))]

    for position, point_id in stops:
        chain.append((position, point_id))

    chain.append((directed_line.length, str(v)))

    edge_length = float(data["length"])

    # Split road into directed segments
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
# 5. RECONSTRUCT OPTIMIZED ROUTES
# -----------------------------------

print("Reconstructing optimized routes...")

route_features = []

for truck_id, group in routes.groupby("truck_id"):

    group = group.sort_values("stop_sequence")

    sequence = group["point_id"].astype(str).tolist()

    # Ignore unused vehicles
    if not any(x.startswith("SYN_") for x in sequence):
        continue

    coordinates = []
    total_distance = 0

    for i in range(len(sequence) - 1):

        source = sequence[i]
        destination = sequence[i + 1]

        path = nx.shortest_path(
            H,
            source,
            destination,
            weight="weight"
        )

        # Reconstruct road geometry
        for j in range(len(path) - 1):

            u = path[j]
            v = path[j + 1]

            # Select minimum-weight parallel edge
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

    if len(coordinates) < 2:
        print("Warning: Empty route for truck", truck_id)
        continue

    route_line = LineString(coordinates)

    route_features.append({
        "truck_id": int(truck_id),
        "stop_count": sum(
            x.startswith("SYN_") for x in sequence
        ),
        "route_distance_m": round(total_distance, 2),
        "geometry": route_line
    })

    print(
        f"Truck {truck_id}: "
        f"{sum(x.startswith('SYN_') for x in sequence)} stops, "
        f"{total_distance / 1000:.2f} km"
    )

# -----------------------------------
# 6. SAVE ROUTE GEOMETRIES
# -----------------------------------

route_gdf = gpd.GeoDataFrame(
    route_features,
    geometry="geometry",
    crs="EPSG:32643"
)

route_gdf.to_file(
    "data/processed/optimized_routes.gpkg",
    driver="GPKG"
)

print("\nROUTE GEOMETRY BUILD COMPLETE")
print("--------------------------------")
print("Active truck routes:", len(route_gdf))
print("Missing road geometries:", missing_edges)
print("Saved: data/processed/optimized_routes.gpkg")

