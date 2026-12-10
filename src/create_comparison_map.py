
import geopandas as gpd
import folium
from folium.plugins import MarkerCluster
import os

print("Loading GIS data...")

baseline = gpd.read_file(
    "data/processed/baseline_routes.gpkg"
).to_crs("EPSG:4326")

optimized = gpd.read_file(
    "data/processed/optimized_routes.gpkg"
).to_crs("EPSG:4326")

points = gpd.read_file(
    "data/processed/collection_points_clean_105_relocated.gpkg"
).to_crs("EPSG:4326")

residential = points[
    points["point_id"].str.startswith("SYN_")
]

depot = points[
    points["point_id"] == "DWCC_155"
]

center_lat = residential.geometry.y.mean()
center_lon = residential.geometry.x.mean()

# -----------------------------------
# CREATE MAP WITH ESRI BACKGROUND
# -----------------------------------

m = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=13,
    tiles=None
)

folium.TileLayer(
    tiles="https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{z}/{y}/{x}",
    attr="Esri, HERE, Garmin, OpenStreetMap contributors",
    name="Esri Street Map",
    overlay=False,
    control=True
).add_to(m)

# -----------------------------------
# BASELINE ROUTES
# -----------------------------------

baseline_group = folium.FeatureGroup(
    name="Baseline Routes (3 Trucks)",
    show=True
)

baseline_colors = {
    1: "red",
    2: "orange",
    3: "purple"
}

for _, row in baseline.iterrows():

    coords = [
        (lat, lon)
        for lon, lat in row.geometry.coords
    ]

    folium.PolyLine(
        coords,
        color=baseline_colors[int(row.truck_id)],
        weight=4,
        opacity=0.75,
        tooltip=(
            f"Baseline Truck {int(row.truck_id)} | "
            f"{row.stop_count} stops | "
            f"{row.route_distance_m / 1000:.2f} km"
        )
    ).add_to(baseline_group)

baseline_group.add_to(m)

# -----------------------------------
# OPTIMIZED ROUTES
# -----------------------------------

optimized_group = folium.FeatureGroup(
    name="Optimized Routes (2 Trucks)",
    show=True
)

optimized_colors = {
    2: "blue",
    3: "green"
}

for _, row in optimized.iterrows():

    coords = [
        (lat, lon)
        for lon, lat in row.geometry.coords
    ]

    folium.PolyLine(
        coords,
        color=optimized_colors[int(row.truck_id)],
        weight=5,
        opacity=0.9,
        tooltip=(
            f"Optimized Truck {int(row.truck_id)} | "
            f"{row.stop_count} stops | "
            f"{row.route_distance_m / 1000:.2f} km"
        )
    ).add_to(optimized_group)

optimized_group.add_to(m)

# -----------------------------------
# COLLECTION POINTS
# -----------------------------------

points_group = folium.FeatureGroup(
    name="100 Collection Points",
    show=True
)

cluster = MarkerCluster().add_to(points_group)

for _, row in residential.iterrows():

    folium.CircleMarker(
        location=[row.geometry.y, row.geometry.x],
        radius=4,
        color="darkblue",
        fill=True,
        fill_opacity=0.7,
        tooltip=str(row.point_id)
    ).add_to(cluster)

points_group.add_to(m)

# -----------------------------------
# DEPOT
# -----------------------------------

for _, row in depot.iterrows():

    folium.Marker(
        location=[row.geometry.y, row.geometry.x],
        tooltip="DWCC_155 - Simulated Depot",
        popup="Chowdeshwari DWCC candidate (simulated depot)",
        icon=folium.Icon(
            color="black",
            icon="home"
        )
    ).add_to(m)

# -----------------------------------
# COMPARISON PANEL
# -----------------------------------

baseline_km = baseline.route_distance_m.sum() / 1000
optimized_km = optimized.route_distance_m.sum() / 1000

saved_km = baseline_km - optimized_km
reduction = saved_km / baseline_km * 100

panel = f"""
<div style="
position: fixed;
top: 15px;
left: 55px;
width: 285px;
background-color: white;
border: 2px solid #555;
z-index: 9999;
padding: 12px;
font-size: 13px;
border-radius: 8px;
">
<h4 style="margin-top:0;">Yelahanka Waste Route Comparison</h4>
<b>Baseline</b><br>
Trucks: 3<br>
Distance: {baseline_km:.2f} km<br><br>
<b>Optimized</b><br>
Trucks: 2<br>
Distance: {optimized_km:.2f} km<br><br>
<hr>
<b>Distance saved:</b> {saved_km:.2f} km<br>
<b>Distance reduction:</b> {reduction:.2f}%
</div>
"""

m.get_root().html.add_child(
    folium.Element(panel)
)

# -----------------------------------
# SAVE MAP
# -----------------------------------

folium.LayerControl(
    collapsed=False
).add_to(m)

os.makedirs("outputs", exist_ok=True)

output_file = "outputs/yelahanka_route_comparison.html"

m.save(output_file)

print("\nCOMPARISON MAP COMPLETE")
print("-----------------------")
print("Baseline distance:", round(baseline_km, 2), "km")
print("Optimized distance:", round(optimized_km, 2), "km")
print("Distance saved:", round(saved_km, 2), "km")
print("Reduction:", round(reduction, 2), "%")
print("Saved:", output_file)
