
import geopandas as gpd
from shapely.geometry import box
import os

# Read road network and DWCC locations
roads = gpd.read_file(
    "data/raw/yelahanka_roads.gpkg",
    layer="edges"
)

dwcc = gpd.read_file(
    "data/raw/bbmp_dwcc.kml",
    driver="KML"
)

# Get the geographical extent of the road network
minx, miny, maxx, maxy = roads.total_bounds

study_area = box(minx, miny, maxx, maxy)

# Keep DWCC points inside this extent
dwcc_yelahanka = dwcc[dwcc.geometry.within(study_area)].copy()

print("Total BBMP DWCC locations:", len(dwcc))
print("Locations inside road network extent:", len(dwcc_yelahanka))

print("\nDWCC locations found:")
print(
    dwcc_yelahanka[
        ["DWCCName", "KGISWardID", "KGISVillageID"]
    ].to_string(index=False)
)

# Save filtered locations
os.makedirs("data/processed", exist_ok=True)

output = "data/processed/yelahanka_dwcc_candidates.gpkg"

dwcc_yelahanka.to_file(output, driver="GPKG")

print("\nSaved to:", output)
