
import geopandas as gpd

file = "data/raw/waste_locations.gpkg"

waste = gpd.read_file(file)

print("CRS:", waste.crs)
print("Total locations:", len(waste))
print("\nColumns:")
print(waste.columns.tolist())

print("\nLocation details:")
print(waste.drop(columns="geometry").to_string(index=False))

print("\nCoordinates:")
print(waste.geometry.to_string())
