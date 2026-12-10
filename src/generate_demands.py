import geopandas as gpd
import pandas as pd
import random

# Reproducible simulated demands
random.seed(42)

# Load collection points
points = gpd.read_file(
    "data/processed/collection_points_clean_105_relocated.gpkg"
)

# Keep only synthetic residential stops
stops = points[
    points["point_id"].str.startswith("SYN_")
].copy()

stops = stops.sort_values("point_id")

# Generate simulated waste demand (kg)
stops["demand_kg"] = [
    random.randint(10, 30)
    for _ in range(len(stops))
]

# Save demand data
demands = stops[["point_id", "demand_kg"]]

demands.to_csv(
    "data/processed/collection_demands.csv",
    index=False
)

# Display summary
print("DEMAND GENERATION COMPLETE")
print("---------------------------")
print("Collection stops:", len(demands))
print("Total simulated waste:", demands["demand_kg"].sum(), "kg")
print("Average demand:", round(demands["demand_kg"].mean(), 2), "kg")
print("Minimum demand:", demands["demand_kg"].min(), "kg")
print("Maximum demand:", demands["demand_kg"].max(), "kg")
print("Total truck capacity:", 3 * 1000, "kg")
print("Saved: data/processed/collection_demands.csv")

