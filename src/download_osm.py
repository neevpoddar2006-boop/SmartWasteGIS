
import os
import osmnx as ox
import geopandas as gpd

# Project settings
PLACE = (
    "BMS Institute of Technology and Management, "
    "Avalahalli, Bengaluru, Karnataka, India"
)

RADIUS = 4000  # 4 km in metres

# Output directory
OUTPUT = "data/raw"
os.makedirs(OUTPUT, exist_ok=True)

# OSMnx settings
ox.settings.use_cache = True
ox.settings.log_console = True

print("Finding BMSIT location...")

# Geocode BMSIT
place_gdf = ox.geocode_to_gdf(PLACE)

# Find its centre
geometry = place_gdf.geometry.iloc[0]

if geometry.geom_type == "Point":
    center = geometry
else:
    center = geometry.representative_point()

latitude = center.y
longitude = center.x

print("Latitude:", latitude)
print("Longitude:", longitude)

# Download road network
print("Downloading road network...")

G = ox.graph_from_point(
    (latitude, longitude),
    dist=RADIUS,
    network_type="drive",
    simplify=True
)

# Save road network
ox.save_graphml(
    G,
    filepath=f"{OUTPUT}/yelahanka_roads.graphml"
)

ox.save_graph_geopackage(
    G,
    filepath=f"{OUTPUT}/yelahanka_roads.gpkg"
)

# Download waste-related OSM features
print("Downloading waste locations...")

tags = {
    "amenity": ["waste_disposal", "recycling"],
    "landuse": ["landfill"],
    "recycling_type": "centre"
}

waste = ox.features_from_point(
    (latitude, longitude),
    tags=tags,
    dist=RADIUS
)

if not waste.empty:
    waste = waste.reset_index()
    waste = gpd.GeoDataFrame(
        waste, geometry="geometry", crs="EPSG:4326"
    )
    waste.to_file(
        f"{OUTPUT}/waste_locations.gpkg",
        driver="GPKG"
    )
    print("Waste locations found:", len(waste))
else:
    print("No mapped waste locations found in this area.")

print("Road nodes:", len(G.nodes))
print("Road edges:", len(G.edges))

print("\nPHASE 2: OSM DOWNLOAD COMPLETED!")
