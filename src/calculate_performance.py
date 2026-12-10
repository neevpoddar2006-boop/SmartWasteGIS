
import pandas as pd

# Load route comparison
df = pd.read_csv(
    "data/processed/route_comparison.csv"
)

# Simulation assumptions
AVERAGE_SPEED_KMH = 20
FUEL_EFFICIENCY_KM_PER_L = 4
CO2_PER_LITRE = 2.68

# Calculate performance
df["Estimated_time_hours"] = (
    df["Distance_km"] / AVERAGE_SPEED_KMH
)

df["Estimated_fuel_litres"] = (
    df["Distance_km"] / FUEL_EFFICIENCY_KM_PER_L
)

df["Estimated_CO2_kg"] = (
    df["Estimated_fuel_litres"] * CO2_PER_LITRE
)

print("\nENVIRONMENTAL AND OPERATIONAL COMPARISON")
print("=" * 65)
print(df.round(2).to_string(index=False))

# Calculate savings
baseline = df.iloc[0]
optimized = df.iloc[1]

print("\nSAVINGS")
print("=" * 40)

for column, label in [
    ("Estimated_time_hours", "Travel time"),
    ("Estimated_fuel_litres", "Fuel"),
    ("Estimated_CO2_kg", "CO2 emissions")
]:
    saving = baseline[column] - optimized[column]
    percentage = saving / baseline[column] * 100

    print(
        f"{label}: {saving:.2f} "
        f"({percentage:.2f}% reduction)"
    )

df.to_csv(
    "data/processed/performance_comparison.csv",
    index=False
)

print("\nSaved: data/processed/performance_comparison.csv")

