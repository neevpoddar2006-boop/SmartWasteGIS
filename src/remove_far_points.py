import geopandas as gpd

input_file = "data/processed/snapped_collection_points_106.gpkg"
output_file = "data/processed/collection_points_clean_105.gpkg"

points = gpd.read_file(input_file)

points = points[points["point_id"] != "DWCC_158"].copy()

points.to_file(output_file, driver="GPKG")

print("Cleaning completed!")
print("Remaining points:", len(points))
print("Removed point: DWCC_158")
print("Saved to:", output_file)
