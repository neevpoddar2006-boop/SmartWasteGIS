
import geopandas as gpd

# Load the existing clean collection points
input_file = "data/processed/collection_points_clean_105_fixed.gpkg"

points = gpd.read_file(input_file)
points["u"] = points["u"].astype(str)
points["v"] = points["v"].astype(str)

# Load projected road network
roads = gpd.read_file(
    "data/processed/yelahanka_roads_projected.gpkg"
)

# Selected replacement roads
relocations = {
    "SYN_020": ("12114566996", "12114566997", 1),
    "SYN_094": ("2246494835", "14298372182", 0),
}

for point_id, (u, v, key) in relocations.items():

    # Find the exact road segment
    road = roads[
        (roads.u.astype(str) == u) &
        (roads.v.astype(str) == v) &
        (roads.key.astype(int) == key)
    ]

    if len(road) != 1:
        raise ValueError(
            f"Expected one road for {point_id}, found {len(road)}"
        )

    road = road.iloc[0]
    index = points.index[points.point_id == point_id][0]

    # Preserve the original point geometry
    original_geometry = points.loc[index, "geometry"]

    # Project the point onto the replacement road
    line = road.geometry
    position = line.project(original_geometry)
    new_geometry = line.interpolate(position)

    # Calculate relocation distance
    relocation_distance = original_geometry.distance(new_geometry)

    # Update point location and road association
    points.at[index, "geometry"] = new_geometry
    points.at[index, "u"] = u
    points.at[index, "v"] = v
    points.at[index, "key"] = key
    points.at[index, "snapped_x"] = new_geometry.x
    points.at[index, "snapped_y"] = new_geometry.y
    points.at[index, "snap_distance_m"] = 0.0
    points.at[index, "relocation_distance_m"] = relocation_distance

    print(
        point_id,
        "relocated by",
        round(relocation_distance, 2),
        "metres"
    )

# Save as a separate file
output_file = (
    "data/processed/collection_points_clean_105_relocated.gpkg"
)

points.to_file(output_file, driver="GPKG")

print("\nRelocation complete!")
print("Saved:", output_file)

