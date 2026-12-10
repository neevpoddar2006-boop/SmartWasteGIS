
import geopandas as gpd
import networkx as nx
import pandas as pd

from pyproj import Transformer

# 1. Load data
G = nx.read_graphml("data/raw/yelahanka_roads.graphml")

roads = gpd.read_file(
    "data/processed/yelahanka_roads_projected.gpkg"
)

points = gpd.read_file(
    "data/processed/collection_points_clean_105_relocated.gpkg"
)

# 2. Coordinate transformation
transformer = Transformer.from_crs(
    "EPSG:4326",
    "EPSG:32643",
    always_xy=True
)

# 3. Index road geometries by endpoints and edge key
road_lookup = {}

for road in roads.itertuples():
    key = (
        frozenset([str(road.u), str(road.v)]),
        round(float(road.length), 3)
    )
    road_lookup[key] = road.geometry

# 4. Associate collection points with physical road edges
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

# 5. Build a directed graph with collection points inserted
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

    # Determine geometry orientation relative to graph u -> v
    ux, uy = transformer.transform(
        float(G.nodes[u]["x"]),
        float(G.nodes[u]["y"])
    )

    start = line.coords[0]
    end = line.coords[-1]

    start_dist = ((start[0] - ux)**2 + (start[1] - uy)**2)**0.5
    end_dist = ((end[0] - ux)**2 + (end[1] - uy)**2)**0.5

    aligned = start_dist <= end_dist

    # Find collection points on this physical edge
    stops = []

    for point_id, geometry in edge_points.get(edge_key, []):

        position = line.project(geometry)

        if not aligned:
            position = line.length - position

        position = max(0, min(line.length, position))

        stops.append((position, point_id))

    stops.sort(key=lambda x: x[0])

    # Split directed edge at collection points
    chain = [(0, str(u))]

    for position, point_id in stops:
        chain.append((position, point_id))

    chain.append((line.length, str(v)))

    edge_length = float(data["length"])

    for i in range(len(chain) - 1):

        d1, n1 = chain[i]
        d2, n2 = chain[i + 1]

        weight = (
            max(0, d2 - d1) / line.length * edge_length
            if line.length > 0 else 0
        )

        H.add_edge(n1, n2, weight=weight)
    # DEBUG: Check collection point connectivity
# DEBUG: Investigate disconnected collection points
for pid in ["SYN_020", "SYN_094"]:
    print("\nPOINT:", pid)

    print("Reachable nodes:", len(nx.descendants(H, pid)))
    print("Nodes that can reach point:", len(nx.ancestors(H, pid)))

    for node in list(H.predecessors(pid)) + list(H.successors(pid)):
        print(
            "Connected road node:", node,
            "| Incoming:", H.in_degree(node),
            "| Outgoing:", H.out_degree(node)
        )

# 6. Calculate shortest-path distance matrix
point_ids = points["point_id"].astype(str).tolist()

matrix = pd.DataFrame(
    index=point_ids,
    columns=point_ids,
    dtype=float
)

for source in point_ids:

    distances = nx.single_source_dijkstra_path_length(
        H,
        source,
        weight="weight"
    )

    for destination in point_ids:
        matrix.loc[source, destination] = distances.get(
            destination,
            float("inf")
        )

# 7. Save results
matrix.to_csv(
    "data/processed/distance_matrix_105.csv"
)

# 8. Report
print("\nDISTANCE MATRIX BUILD COMPLETE")
print("--------------------------------")
print("Collection points:", len(point_ids))
print("Directed graph nodes:", H.number_of_nodes())
print("Directed graph edges:", H.number_of_edges())
print("Road edges without geometry:", missing_edges)
print("Matrix dimensions:", matrix.shape)
print("Unreachable pairs:", int(matrix.isin([float("inf")]).sum().sum()))
print("Saved: data/processed/distance_matrix_105.csv")

