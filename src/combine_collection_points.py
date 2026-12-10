
import geopandas as gpd

# Load datasets
synthetic = gpd.read_file(
    "data/processed/synthetic_residential_points_100.gpkg"
)

dwcc = gpd.read_file(
    "data/processed/yelahanka_dwcc_candidates.gpkg"
)

# Convert DWCCs to the same CRS
dwcc = dwcc.to_crs(synthetic.crs)

# Standardize columns
synthetic_points = synthetic[
    ["point_id", "point_type", "source", "geometry"]
].copy()

dwcc_points = dwcc.copy()
dwcc_points["point_id"] = (
    "DWCC_" + dwcc_points["KGISDWCCID"].astype(str)
)
dwcc_points["point_type"] = "bbmp_dwcc_candidate"
dwcc_points["source"] = "BBMP_KGIS"

dwcc_points = dwcc_points[
    ["point_id", "point_type", "source", "geometry"]
]

# Combine
combined = gpd.GeoDataFrame(
    __import__("pandas").concat(
        [synthetic_points, dwcc_points],
        ignore_index=True
    ),
    geometry="geometry",
    crs=synthetic.crs
)

# Save
output = "data/processed/all_collection_points_106.gpkg"

combined.to_file(output, driver="GPKG")

print("Total collection points:", len(combined))
print("\nSource breakdown:")
print(combined["source"].value_counts())
print("\nSaved to:", output)

