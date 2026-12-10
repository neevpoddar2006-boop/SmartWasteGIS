
import geopandas as gpd

file = "data/raw/bbmp_dwcc.kml"

dwcc = gpd.read_file(file, driver="KML")

print("CRS:", dwcc.crs)
print("Total DWCC records:", len(dwcc))

print("\nColumns:")
print(dwcc.columns.tolist())

print("\nFirst 15 records:")
print(dwcc.drop(columns="geometry").head(15).to_string(index=False))

print("\nGeometry types:")
print(dwcc.geometry.geom_type.value_counts())
