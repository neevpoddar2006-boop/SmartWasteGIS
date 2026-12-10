
import geopandas as gpd
import pandas as pd
import os

# Load projected roads
roads = gpd.read_file(
    "data/processed/yelahanka_roads_projected.gpkg"
)

# Load all 106 collection-point candidates
points = gpd.read_file(
    "data/processed/all_collection_points_106.gpkg"
)

# Ensure both datasets use the same CRS
points = points.to_crs(roads.crs)

# Remove invalid road geometries
roads = roads[
    roads.geometry.notna() & ~roads.geometry.is_empty
].copy()

roads = roads.reset_index(drop=True)
roads["road_index"] = roads.index

print("Road segments:", len(roads))
print("Collection points:", len(points))

# Find nearest road for every collection point
matched = gpd.sjoin_nearest(
    points,
    roads[["road_index", "u", "v", "key", "geometry"]],
    how="left",
    distance_col="snap_distance_m"
)

# If multiple roads are equally near, keep one
matched = (
    matched.sort_values(["point_id", "snap_distance_m", "road_index"])
    .drop_duplicates(subset="point_id")
    .copy()
)

# Preserve original coordinates and calculate snapped coordinates
matched["original_x"] = matched.geometry.x
matched["original_y"] = matched.geometry.y

snapped_geometries = []

for _, row in matched.iterrows():
    road = roads.loc[int(row["road_index"]), "geometry"]
    original_point = row.geometry

    position = road.project(original_point)
    snapped_point = road.interpolate(position)

    snapped_geometries.append(snapped_point)

matched["geometry"] = snapped_geometries

matched["snapped_x"] = matched.geometry.x
matched["snapped_y"] = matched.geometry.y

# Keep useful routing information
result = gpd.GeoDataFrame(
    matched[
        [
            "point_id",
            "point_type",
            "source",
            "snap_distance_m",
            "original_x",
            "original_y",
            "snapped_x",
            "snapped_y",
            "u",
            "v",
            "key",
            "geometry"
        ]
    ],
    geometry="geometry",
    crs=roads.crs
)

# Save as a separate file
os.makedirs("data/processed", exist_ok=True)

output = "data/processed/snapped_collection_points_106.gpkg"

result.to_file(output, driver="GPKG")

print("\n--- SNAPPING RESULTS ---")
print("Total snapped points:", len(result))
print("Unique point IDs:", result["point_id"].nunique())
print(
    "Average snapping distance:",
    round(result["snap_distance_m"].mean(), 2),
    "metres"
)
print(
    "Maximum snapping distance:",
    round(result["snap_distance_m"].max(), 2),
    "metres"
)

print("\nSource breakdown:")
print(result["source"].value_counts())

print("\nSaved to:", output)
