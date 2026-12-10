
import geopandas as gpd
from itertools import combinations

file = "data/processed/yelahanka_dwcc_candidates.gpkg"

dwcc = gpd.read_file(file)

# Project points to metres
dwcc_m = dwcc.to_crs(epsg=32643)

print("DWCC candidate details:\n")

for i, row in dwcc.iterrows():
    point = dwcc_m.geometry.iloc[i]

    print(f"Record {i + 1}")
    print("Name:", row["DWCCName"])
    print("DWCC ID:", row["KGISDWCCID"])
    print("Object ID:", row["OBJECTID"])
    print("Ward ID:", row["KGISWardID"])
    print("Village ID:", row["KGISVillageID"])
    print("Longitude:", dwcc.geometry.iloc[i].x)
    print("Latitude:", dwcc.geometry.iloc[i].y)
    print()

print("--- DISTANCES BETWEEN CENTRES ---")

for i, j in combinations(range(len(dwcc_m)), 2):
    distance = dwcc_m.geometry.iloc[i].distance(
        dwcc_m.geometry.iloc[j]
    )

    print(
        f"{dwcc.iloc[i]['DWCCName']} <-> "
        f"{dwcc.iloc[j]['DWCCName']}: "
        f"{distance:.2f} metres"
    )
import geopandas as gpd

file = "data/processed/snapped_collection_points_106.gpkg"
points = gpd.read_file(file)

dwcc = points[points["source"] == "BBMP_KGIS"]

print("\n--- DWCC ROAD SNAPPING DETAILS ---")

print(
    dwcc[
        [
            "point_id",
            "snap_distance_m",
            "original_x",
            "original_y",
            "snapped_x",
            "snapped_y"
        ]
    ].sort_values("snap_distance_m").to_string(index=False)
)