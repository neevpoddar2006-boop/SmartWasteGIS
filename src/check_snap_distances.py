
import geopandas as gpd

file = "data/processed/snapped_collection_points_106.gpkg"

points = gpd.read_file(file)

print("--- POINTS MORE THAN 50 METRES FROM ROADS ---")

far = points[points["snap_distance_m"] > 50]

print("Number of distant points:", len(far))

print(
    far[
        ["point_id", "point_type", "source", "snap_distance_m"]
    ].sort_values("snap_distance_m", ascending=False).to_string(index=False)
)

print("\n--- DISTANCE STATISTICS ---")
print(points["snap_distance_m"].describe())

print("\n--- SOURCE-WISE AVERAGE DISTANCE ---")
print(points.groupby("source")["snap_distance_m"].mean())
