import os
import geopandas as gpd
import folium

# Load project data
print("Loading GIS data...")

routes = gpd.read_file("data/processed/optimized_routes.gpkg")
points = gpd.read_file(
    "data/processed/collection_points_clean_105_relocated.gpkg"
)
roads = gpd.read_file("data/processed/yelahanka_roads_projected.gpkg")

# Convert all layers to latitude/longitude for Folium
routes = routes.to_crs(epsg=4326)
points = points.to_crs(epsg=4326)
roads = roads.to_crs(epsg=4326)

# Find collection points and simulated depot
stops = points[points["point_id"].str.startswith("SYN_")]
depot = points[points["point_id"] == "DWCC_155"]

# Map centre
center_lat = stops.geometry.y.mean()
center_lon = stops.geometry.x.mean()

m = folium.Map(
    location=[center_lat, center_lon],
    zoom_start=13,
    tiles="CartoDB positron"
)

# Road network layer (initially hidden)
road_layer = folium.FeatureGroup(
    name="Yelahanka Road Network",
    show=False
)

folium.GeoJson(
    roads,
    style_function=lambda feature: {
        "color": "#999999",
        "weight": 1,
        "opacity": 0.45
    }
).add_to(road_layer)

road_layer.add_to(m)

# Collection points layer
stop_layer = folium.FeatureGroup(name="100 Collection Points")

for _, point in stops.iterrows():
    folium.CircleMarker(
        location=[
            point.geometry.y,
            point.geometry.x
        ],
        radius=3,
        color="blue",
        fill=True,
        fill_opacity=0.75,
        tooltip=point["point_id"]
    ).add_to(stop_layer)

stop_layer.add_to(m)

# Optimized truck routes
truck_colors = {
    2: "blue",
    3: "green"
}

for _, route in routes.iterrows():
    truck_id = int(route["truck_id"])
    color = truck_colors.get(truck_id, "purple")

    route_layer = folium.FeatureGroup(
        name=f"Truck {truck_id} Route"
    )

    folium.GeoJson(
        route.geometry,
        style_function=lambda feature, c=color: {
            "color": c,
            "weight": 5,
            "opacity": 0.85
        },
        tooltip=(
            f"Truck {truck_id} | "
            f"{route['stop_count']} stops | "
            f"{route['route_distance_m'] / 1000:.2f} km"
        )
    ).add_to(route_layer)

    route_layer.add_to(m)

# Simulated depot marker
if not depot.empty:
    d = depot.iloc[0]

    folium.Marker(
        location=[d.geometry.y, d.geometry.x],
        tooltip="DWCC_155 - Simulated Depot",
        popup="Chowdeshwari DWCC candidate<br>Selected simulated depot",
        icon=folium.Icon(color="red", icon="home")
    ).add_to(m)

# Layer controls
folium.LayerControl(collapsed=False).add_to(m)

# Fit map around collection points
bounds = stops.total_bounds
m.fit_bounds([
    [bounds[1], bounds[0]],
    [bounds[3], bounds[2]]
])

# Save map
os.makedirs("outputs", exist_ok=True)

output_file = "outputs/yelahanka_optimized_routes.html"
m.save(output_file)

print("\nMAP CREATION COMPLETE")
print("----------------------")
print("Collection points:", len(stops))
print("Truck routes:", len(routes))
print("Road segments:", len(roads))
print("Saved:", output_file)
