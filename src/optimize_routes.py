
import pandas as pd
from ortools.constraint_solver import pywrapcp, routing_enums_pb2

# -------------------------------
# 1. LOAD DATA
# -------------------------------

matrix = pd.read_csv(
    "data/processed/distance_matrix_105.csv",
    index_col=0
)

demands_df = pd.read_csv(
    "data/processed/collection_demands.csv"
)

DEPOT = "DWCC_155"
NUM_VEHICLES = 3
TRUCK_CAPACITY = 1000

# Only residential collection points
stops = sorted(demands_df["point_id"].tolist())

# Depot is node 0
node_ids = [DEPOT] + stops

# Extract the required road-distance matrix
distance_matrix = (
    matrix.loc[node_ids, node_ids]
    .round()
    .astype(int)
    .values
    .tolist()
)

# Demand at depot is zero
demand_lookup = dict(
    zip(demands_df["point_id"], demands_df["demand_kg"])
)

demands = [0] + [
    int(demand_lookup[stop]) for stop in stops
]

# -------------------------------
# 2. CREATE ROUTING MODEL
# -------------------------------

manager = pywrapcp.RoutingIndexManager(
    len(node_ids),
    NUM_VEHICLES,
    0
)

routing = pywrapcp.RoutingModel(manager)

# Distance callback
def distance_callback(from_index, to_index):
    from_node = manager.IndexToNode(from_index)
    to_node = manager.IndexToNode(to_index)

    return distance_matrix[from_node][to_node]

distance_callback_index = routing.RegisterTransitCallback(
    distance_callback
)

routing.SetArcCostEvaluatorOfAllVehicles(
    distance_callback_index
)

# Demand callback
def demand_callback(from_index):
    node = manager.IndexToNode(from_index)
    return demands[node]

demand_callback_index = routing.RegisterUnaryTransitCallback(
    demand_callback
)

# Truck capacity constraint
routing.AddDimensionWithVehicleCapacity(
    demand_callback_index,
    0,
    [TRUCK_CAPACITY] * NUM_VEHICLES,
    True,
    "Capacity"
)

# -------------------------------
# 3. SOLVER SETTINGS
# -------------------------------

search_parameters = (
    pywrapcp.DefaultRoutingSearchParameters()
)

search_parameters.first_solution_strategy = (
    routing_enums_pb2.FirstSolutionStrategy.PATH_CHEAPEST_ARC
)

search_parameters.local_search_metaheuristic = (
    routing_enums_pb2.LocalSearchMetaheuristic.GUIDED_LOCAL_SEARCH
)

search_parameters.time_limit.seconds = 30

# -------------------------------
# 4. SOLVE
# -------------------------------

solution = routing.SolveWithParameters(
    search_parameters
)

if solution is None:
    print("No feasible solution found.")
    raise SystemExit

# -------------------------------
# 5. DISPLAY AND SAVE ROUTES
# -------------------------------

all_routes = []
total_distance = 0
total_demand = 0

print("\nCVRP OPTIMIZATION RESULTS")
print("=" * 45)

for vehicle_id in range(NUM_VEHICLES):

    index = routing.Start(vehicle_id)
    route_distance = 0
    route_demand = 0
    sequence = 0

    route_stops = []

    while not routing.IsEnd(index):

        node = manager.IndexToNode(index)
        point_id = node_ids[node]

        if node != 0:
            route_demand += demands[node]

        next_index = solution.Value(
            routing.NextVar(index)
        )

        leg_distance = routing.GetArcCostForVehicle(
            index,
            next_index,
            vehicle_id
        )

        route_distance += leg_distance

        route_stops.append({
            "truck_id": vehicle_id + 1,
            "stop_sequence": sequence,
            "point_id": point_id,
            "demand_kg": demands[node],
            "leg_distance_m": leg_distance
        })

        sequence += 1
        index = next_index

    # Add return to depot
    route_stops.append({
        "truck_id": vehicle_id + 1,
        "stop_sequence": sequence,
        "point_id": DEPOT,
        "demand_kg": 0,
        "leg_distance_m": 0
    })

    all_routes.extend(route_stops)

    total_distance += route_distance
    total_demand += route_demand

    print(f"\nTruck {vehicle_id + 1}")
    print("Stops:", sequence - 1)
    print("Waste collected:", route_demand, "kg")
    print("Route distance:", round(route_distance / 1000, 2), "km")
    print("Capacity used:", round(route_demand / TRUCK_CAPACITY * 100, 1), "%")

# Save route details
routes_df = pd.DataFrame(all_routes)

routes_df.to_csv(
    "data/processed/cvrp_routes.csv",
    index=False
)

print("\n" + "=" * 45)
print("TOTAL RESULTS")
print("Total waste:", total_demand, "kg")
print("Total distance:", round(total_distance / 1000, 2), "km")
print("Vehicles:", NUM_VEHICLES)
print("Saved: data/processed/cvrp_routes.csv")

