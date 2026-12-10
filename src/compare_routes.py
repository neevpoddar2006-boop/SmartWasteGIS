
import pandas as pd

baseline = pd.read_csv(
    "data/processed/baseline_routes.csv"
)

optimized = pd.read_csv(
    "data/processed/cvrp_routes.csv"
)

baseline_distance = baseline["distance_m"].sum()

optimized_distance = (
    optimized.groupby("truck_id")["leg_distance_m"]
    .sum()
    .sum()
)

saved = baseline_distance - optimized_distance

reduction = saved / baseline_distance * 100

comparison = pd.DataFrame([
    {
        "Scenario": "Baseline",
        "Distance_km": round(baseline_distance / 1000, 2),
        "Trucks_used": len(baseline),
    },
    {
        "Scenario": "Optimized",
        "Distance_km": round(optimized_distance / 1000, 2),
        "Trucks_used": optimized[
            optimized["point_id"].str.startswith("SYN_")
        ]["truck_id"].nunique(),
    }
])

comparison.to_csv(
    "data/processed/route_comparison.csv",
    index=False
)

print("\nROUTE COMPARISON")
print(comparison.to_string(index=False))

print("\nDistance saved:", round(saved / 1000, 2), "km")
print("Distance reduction:", round(reduction, 2), "%")

print("\nSaved: data/processed/route_comparison.csv")

