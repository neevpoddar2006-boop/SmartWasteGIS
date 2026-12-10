
import pandas as pd
import math

# Load distance matrix and demand data
matrix = pd.read_csv(
    "data/processed/distance_matrix_105.csv",
    index_col=0
)

demands_df = pd.read_csv(
    "data/processed/collection_demands.csv"
)

DEPOT = "DWCC_155"
NUM_TRUCKS = 3
CAPACITY = 1000

# Sort collection points by ID
stops = demands_df.sort_values("point_id").to_dict("records")

# Assign stops sequentially without optimization
routes = [[] for _ in range(NUM_TRUCKS)]
loads = [0] * NUM_TRUCKS

truck = 0

for stop in stops:
    demand = int(stop["demand_kg"])

    # Find a truck with sufficient remaining capacity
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

# Calculate route distances
results = []

for i, route in enumerate(routes):

    if not route:
        continue

    sequence = [DEPOT] + [
        stop["point_id"] for stop in route
    ] + [DEPOT]

    distance = sum(
        int(round(matrix.loc[sequence[j], sequence[j + 1]]))
        for j in range(len(sequence) - 1)
    )

    results.append({
        "truck_id": i + 1,
        "stops": len(route),
        "waste_kg": loads[i],
        "distance_m": distance
    })

baseline = pd.DataFrame(results)

baseline.to_csv(
    "data/processed/baseline_routes.csv",
    index=False
)

print("\nBASELINE ROUTE RESULTS")
print("=" * 40)
print(baseline.to_string(index=False))
print("\nTotal baseline distance:",
      round(baseline["distance_m"].sum() / 1000, 2), "km")

print("Saved: data/processed/baseline_routes.csv")


