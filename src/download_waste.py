
import osmnx as ox
import geopandas as gpd

# BMSIT coordinates
LAT = 13.1337434
LON = 77.5681741
DISTANCE = 4000

# Output file
OUTPUT = "data/raw/waste_locations.gpkg"

print("Downloading waste-location data...")

tags = {
    "amenity": ["waste_disposal", "recycling"],
    "landuse": "landfill",
    "recycling_type": "centre"
}

try:
    waste = ox.features_from_point(
        (LAT, LON),
        tags=tags,
        dist=DISTANCE
    )

    if waste.empty:
        print("No mapped waste locations found.")
    else:
        waste = waste.reset_index()
        waste = waste[
            waste.geometry.notna()
        ]

        waste.to_file(OUTPUT, driver="GPKG")

        print("Waste-location download successful!")
        print("Total locations:", len(waste))
        print("Saved to:", OUTPUT)

except Exception as e:
    print("Download failed:", e)
 