
import geopandas as gpd
import random
import os

# Reproducible random locations
random.seed(42)

# Load projected Yelahanka roads
roads = gpd.read_file(
    "data/processed/yelahanka_roads_projected.gpkg"
)

# Select residential roads
residential = roads[
    roads["highway"].astype(str) == "residential"
].copy()

if residential.empty:
    raise ValueError("No residential roads found!")

# Keep valid road geometries
residential = residential[
    residential.geometry.notna()
    & ~residential.geometry.is_empty
]

# Generate 100 synthetic points along residential roads
weights = residential.geometry.length.tolist()
total_length = sum(weights)

points = []

for i in range(100):
    road = random.choices(
        list(residential.geometry),
        weights=weights,
        k=1
    )[0]

    distance = random.random() * road.length
    point = road.interpolate(distance)

    points.append({
        "point_id": f"SYN_{i + 1:03d}",
        "point_type": "synthetic_residential",
        "source": "simulated",
        "geometry": point
    })

# Create GeoDataFrame
synthetic = gpd.GeoDataFrame(
    points,
    geometry="geometry",
    crs=roads.crs
)

# Save output
os.makedirs("data/processed", exist_ok=True)

output = (
    "data/processed/"
    "synthetic_residential_points_100.gpkg"
)

synthetic.to_file(output, driver="GPKG")

print("Synthetic points generated:", len(synthetic))
print("CRS:", synthetic.crs)
print("Geometry:", synthetic.geometry.geom_type.value_counts().to_dict())
print("Saved to:", output)

