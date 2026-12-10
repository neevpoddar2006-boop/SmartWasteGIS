
import streamlit as st
import pandas as pd
import streamlit.components.v1 as components
import plotly.express as px # type: ignore
from pathlib import Path

# ---------------- CONFIGURATION ----------------
st.set_page_config(
    page_title="Smart Waste Management",
    page_icon="♻️",
    layout="wide"
)

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "processed"
OUTPUT_DIR = BASE_DIR / "outputs"

# ---------------- CUSTOM DESIGN ----------------
st.markdown("""
<style>
.stApp {
    background-color: #f5f8f5;
}
[data-testid="stSidebar"] {
    background-color: #123c2b;
}
[data-testid="stSidebar"] * {
    color: white !important;
}
.main-title {
    font-size: 34px;
    font-weight: 800;
    color: #176b45;
}
.subtitle {
    color: #64756b;
    font-size: 16px;
}
div[data-testid="stMetric"] {
    background: white;
    border: 1px solid #dce9df;
    padding: 18px;
    border-radius: 12px;
    box-shadow: 0 2px 7px rgba(0,0,0,0.04);
}
h1, h2, h3 {
    color: #176b45;
}
</style>
""", unsafe_allow_html=True)

# ---------------- LOAD DATA ----------------
performance = pd.read_csv(
    DATA_DIR / "performance_comparison.csv"
)

performance["Estimated_fuel_cost_INR"] = (
    performance["Estimated_fuel_litres"] * 105
)

baseline = performance[
    performance["Scenario"] == "Baseline"
].iloc[0]

optimized = performance[
    performance["Scenario"] == "Optimized"
].iloc[0]

distance_saved = (
    baseline["Distance_km"] - optimized["Distance_km"]
)

reduction = (
    distance_saved / baseline["Distance_km"]
) * 100

fuel_saved = (
    baseline["Estimated_fuel_litres"]
    - optimized["Estimated_fuel_litres"]
)

cost_saved = (
    baseline["Estimated_fuel_cost_INR"]
    - optimized["Estimated_fuel_cost_INR"]
)

co2_saved = (
    baseline["Estimated_CO2_kg"]
    - optimized["Estimated_CO2_kg"]
)

# ---------------- SIDEBAR ----------------
st.sidebar.title("♻️ Smart Waste GIS")
st.sidebar.caption("Yelahanka | Bengaluru")
st.sidebar.markdown("---")

page = st.sidebar.radio(
    "NAVIGATION",
    [
        "Dashboard Overview",
        "Route Analytics",
        "Environmental Impact",
        "GIS Route Maps",
        "Route Editor",
        "Methodology"
    ]
)

st.sidebar.markdown("---")
st.sidebar.info(
    "GIS-based waste collection route optimization "
    "using road-network analysis and CVRP."
)

# ---------------- HEADER ----------------
st.markdown(
    '<div class="main-title">♻️ Smart Waste Collection</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">GIS-Based Route Optimization System | Yelahanka, Bengaluru</div>',
    unsafe_allow_html=True
)

st.markdown("---")

# ==================================================
# PAGE 1: DASHBOARD OVERVIEW
# ==================================================
if page == "Dashboard Overview":

    st.header("Project Dashboard")

    st.write(
        "An intelligent route planning system designed to "
        "reduce waste collection distance, fuel consumption "
        "and environmental impact."
    )

    st.subheader("Key Performance Indicators")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Baseline Distance",
        f'{baseline["Distance_km"]:.2f} km'
    )

    c2.metric(
        "Optimized Distance",
        f'{optimized["Distance_km"]:.2f} km',
        f'-{distance_saved:.2f} km'
    )

    c3.metric(
        "Distance Reduction",
        f'{reduction:.2f}%'
    )

    c4.metric(
        "Trucks Used",
        f'{int(optimized["Trucks_used"])}'
    )

    st.markdown("---")

    st.subheader("Route Distance Comparison")

    chart_data = pd.DataFrame({
        "Scenario": ["Baseline", "Optimized"],
        "Distance (km)": [
            baseline["Distance_km"],
            optimized["Distance_km"]
        ]
    })

    fig = px.bar(
        chart_data,
        x="Scenario",
        y="Distance (km)",
        color="Scenario",
        color_discrete_sequence=["#9bb9a4", "#16834b"],
        text_auto=".2f"
    )

    fig.update_layout(
        plot_bgcolor="white",
        paper_bgcolor="white",
        showlegend=False,
        yaxis_title="Distance (km)",
        xaxis_title=""
    )

    st.plotly_chart(fig, use_container_width=True)

    st.markdown("---")

    st.subheader("Project Highlights")

    a, b, c = st.columns(3)

    a.info("**100** synthetic residential collection points")
    b.info("**3** available trucks in the simulation")
    c.info("**2** trucks used in the optimized solution")

# ==================================================
# PAGE 2: ROUTE ANALYTICS
# ==================================================
elif page == "Route Analytics":

    st.header("Route Performance Analysis")

    c1, c2 = st.columns(2)

    c1.metric(
        "Distance Saved",
        f"{distance_saved:.2f} km"
    )

    c2.metric(
        "Distance Reduction",
        f"{reduction:.2f}%"
    )

    st.subheader("Detailed Route Comparison")

    distance_chart = pd.DataFrame({
        "Scenario": ["Baseline", "Optimized"],
        "Distance (km)": [
            baseline["Distance_km"],
            optimized["Distance_km"]
        ]
    })

    fig1 = px.bar(
        distance_chart,
        x="Scenario",
        y="Distance (km)",
        color="Scenario",
        text_auto=".2f",
        color_discrete_sequence=["#9bb9a4", "#16834b"]
    )

    st.plotly_chart(fig1, use_container_width=True)

    time_chart = pd.DataFrame({
        "Scenario": ["Baseline", "Optimized"],
        "Estimated Time (hours)": [
            baseline["Estimated_time_hours"],
            optimized["Estimated_time_hours"]
        ]
    })

    st.subheader("Estimated Travel Time")

    fig2 = px.bar(
        time_chart,
        x="Scenario",
        y="Estimated Time (hours)",
        color="Scenario",
        text_auto=".2f",
        color_discrete_sequence=["#9bb9a4", "#16834b"]
    )

    st.plotly_chart(fig2, use_container_width=True)

    st.subheader("Performance Data")

    st.dataframe(
        performance.round(2),
        use_container_width=True,
        hide_index=True
    )

# ==================================================
# PAGE 3: ENVIRONMENTAL IMPACT
# ==================================================
elif page == "Environmental Impact":

    st.header("Environmental and Cost Analysis")

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Fuel Saved",
        f"{fuel_saved:.2f} litres"
    )

    c2.metric(
        "Cost Saved",
        f"₹{cost_saved:,.2f}"
    )

    c3.metric(
        "CO₂ Reduced",
        f"{co2_saved:.2f} kg"
    )

    st.markdown("---")

    fuel_data = pd.DataFrame({
        "Scenario": ["Baseline", "Optimized"],
        "Fuel (litres)": [
            baseline["Estimated_fuel_litres"],
            optimized["Estimated_fuel_litres"]
        ]
    })

    st.subheader("Fuel Consumption")

    fig1 = px.bar(
        fuel_data,
        x="Scenario",
        y="Fuel (litres)",
        color="Scenario",
        text_auto=".2f",
        color_discrete_sequence=["#9bb9a4", "#16834b"]
    )

    st.plotly_chart(fig1, use_container_width=True)

    cost_data = pd.DataFrame({
        "Scenario": ["Baseline", "Optimized"],
        "Fuel Cost (₹)": [
            baseline["Estimated_fuel_cost_INR"],
            optimized["Estimated_fuel_cost_INR"]
        ]
    })

    st.subheader("Estimated Diesel Cost")

    fig2 = px.bar(
        cost_data,
        x="Scenario",
        y="Fuel Cost (₹)",
        color="Scenario",
        text_auto=".2f",
        color_discrete_sequence=["#9bb9a4", "#16834b"]
    )

    st.plotly_chart(fig2, use_container_width=True)

    co2_data = pd.DataFrame({
        "Scenario": ["Baseline", "Optimized"],
        "CO₂ Emissions (kg)": [
            baseline["Estimated_CO2_kg"],
            optimized["Estimated_CO2_kg"]
        ]
    })

    st.subheader("Estimated CO₂ Emissions")

    fig3 = px.bar(
        co2_data,
        x="Scenario",
        y="CO₂ Emissions (kg)",
        color="Scenario",
        text_auto=".2f",
        color_discrete_sequence=["#9bb9a4", "#16834b"]
    )

    st.plotly_chart(fig3, use_container_width=True)

# ==================================================
# PAGE 4: GIS MAPS
# ==================================================
elif page == "GIS Route Maps":

    st.header("Geographic Information System")

    tab1, tab2 = st.tabs([
        "Optimized Routes",
        "Route Comparison"
    ])

    with tab1:

        st.subheader("Optimized Garbage Truck Routes")

        map_file = OUTPUT_DIR / "yelahanka_optimized_routes.html"

        if map_file.exists():
            components.html(
                map_file.read_text(encoding="utf-8"),
                height=680,
                scrolling=True
            )
        else:
            st.error("Optimized route map not found.")

    with tab2:

        st.subheader("Baseline vs Optimized Routes")

        map_file = OUTPUT_DIR / "yelahanka_route_comparison.html"

        if map_file.exists():
            components.html(
                map_file.read_text(encoding="utf-8"),
                height=680,
                scrolling=True
            )
        else:
            st.error("Comparison map not found.")

# ==================================================
# PAGE 5: ROUTE EDITOR
# ==================================================
elif page == "Route Editor":

    st.header("🛠️ Interactive Route Editor")

    st.write(
        "Edit garbage-truck assignments, add or remove collection "
        "points, and change the order of stops."
    )

    ROUTE_FILE = DATA_DIR / "cvrp_routes.csv"
    MATRIX_FILE = DATA_DIR / "distance_matrix_105.csv"
    DEMAND_FILE = DATA_DIR / "collection_demands.csv"
    EDITED_FILE = DATA_DIR / "cvrp_routes_edited.csv"

    # Load original routes only once per session
    if "editable_routes" not in st.session_state:
        if ROUTE_FILE.exists():
            st.session_state.editable_routes = pd.read_csv(ROUTE_FILE)
        else:
            st.error("Original cvrp_routes.csv was not found.")
            st.stop()

    if not MATRIX_FILE.exists() or not DEMAND_FILE.exists():
        st.error("Distance matrix or collection demand file is missing.")
        st.stop()

    # Load distance matrix and demand data
    matrix = pd.read_csv(MATRIX_FILE, index_col=0)
    matrix.index = matrix.index.astype(str)
    matrix.columns = matrix.columns.astype(str)
    matrix = matrix.apply(pd.to_numeric, errors="coerce")

    demands = pd.read_csv(DEMAND_FILE)
    demand_lookup = dict(
        zip(
            demands["point_id"].astype(str),
            demands["demand_kg"]
        )
    )

    available_points = sorted(demand_lookup.keys())
    truck_options = ["Truck 1", "Truck 2", "Truck 3"]
    depot = "DWCC_155"

    # Prepare editable data
    routes = st.session_state.editable_routes.copy()

    routes["point_id"] = routes["point_id"].astype(str)
    routes["truck_id"] = routes["truck_id"].astype(str)
    routes["stop_sequence"] = pd.to_numeric(
        routes["stop_sequence"], errors="coerce"
    )

    routes = routes[
        ["truck_id", "stop_sequence", "point_id"]
    ].copy()

    routes["demand_kg"] = routes["point_id"].map(demand_lookup)

    st.info(
        "Edit the table below. You can add rows, delete rows, "
        "change truck assignments, and modify stop sequence."
    )

    st.subheader("Collection Stop Editor")

    edited_routes = st.data_editor(
        routes,
        use_container_width=True,
        hide_index=True,
        num_rows="dynamic",
        key="route_editor_table",
        column_config={
            "truck_id": st.column_config.SelectboxColumn(
                "Assigned Truck",
                options=truck_options,
                required=True
            ),
            "stop_sequence": st.column_config.NumberColumn(
                "Stop Order",
                min_value=1,
                step=1,
                required=True
            ),
            "point_id": st.column_config.SelectboxColumn(
                "Collection Point",
                options=available_points,
                required=True
            ),
            "demand_kg": st.column_config.NumberColumn(
                "Waste Demand (kg)",
                disabled=True
            )
        }
    )

    st.caption(
        "To add a stop, add a row and select a collection point. "
        "To remove a stop, delete its row. Change its truck to transfer it."
    )

    st.markdown("---")

    # Calculate route distances from the road-network matrix
    def calculate_route_details(data):

        results = []
        total_distance = 0
        total_load = 0

        for truck in truck_options:

            truck_data = data[
                data["truck_id"] == truck
            ].sort_values("stop_sequence")

            previous = depot
            truck_distance = 0
            truck_load = 0

            for _, row in truck_data.iterrows():

                point = str(row["point_id"])

                leg_distance = float(
                    matrix.loc[previous, point]
                )

                truck_distance += leg_distance
                truck_load += float(row["demand_kg"])

                results.append({
                    "truck_id": truck,
                    "stop_sequence": int(row["stop_sequence"]),
                    "point_id": point,
                    "demand_kg": float(row["demand_kg"]),
                    "leg_distance_m": leg_distance
                })

                previous = point

            # Return to depot
            if len(truck_data) > 0:
                truck_distance += float(
                    matrix.loc[previous, depot]
                )

            total_distance += truck_distance
            total_load += truck_load

            st.write(f"**{truck}**")

            c1, c2, c3 = st.columns(3)

            c1.metric("Stops", len(truck_data))
            c2.metric("Waste Load", f"{truck_load:.0f} kg")
            c3.metric("Route Distance", f"{truck_distance / 1000:.2f} km")

            if truck_load > 1000:
                st.error(
                    f"{truck} exceeds the 1,000 kg capacity!"
                )

        return pd.DataFrame(results), total_distance, total_load

    # Save and calculate buttons
    col1, col2 = st.columns(2)

    with col1:
        save_clicked = st.button(
            "💾 Save Edited Routes",
            use_container_width=True,
            type="primary"
        )

    with col2:
        calculate_clicked = st.button(
            "🔄 Recalculate Routes",
            use_container_width=True
        )

    if save_clicked or calculate_clicked:

        edited_routes = edited_routes.copy()

        # Remove blank rows
        edited_routes = edited_routes.dropna(
            subset=["truck_id", "point_id", "stop_sequence"]
        )

        edited_routes["point_id"] = (
            edited_routes["point_id"].astype(str)
        )

        edited_routes["truck_id"] = (
            edited_routes["truck_id"].astype(str)
        )

        edited_routes["stop_sequence"] = pd.to_numeric(
            edited_routes["stop_sequence"],
            errors="coerce"
        )

        # Validation
        errors = []

        if edited_routes["point_id"].duplicated().any():
            errors.append(
                "A collection point has been assigned more than once."
            )

        if not edited_routes["point_id"].isin(available_points).all():
            errors.append(
                "One or more collection points are invalid."
            )

        if not edited_routes["truck_id"].isin(truck_options).all():
            errors.append("Invalid truck assignment.")

        if edited_routes["stop_sequence"].isna().any():
            errors.append("Every stop must have a valid sequence number.")

        edited_routes["demand_kg"] = (
            edited_routes["point_id"].map(demand_lookup)
        )

        if edited_routes["demand_kg"].isna().any():
            errors.append("Waste demand could not be found for a stop.")

        if not errors:

            # Sort and make stop numbers sequential per truck
            edited_routes = edited_routes.sort_values(
                ["truck_id", "stop_sequence"]
            ).copy()

            edited_routes["stop_sequence"] = (
                edited_routes.groupby("truck_id").cumcount() + 1
            )

            calculated, total_distance, total_load = (
                calculate_route_details(edited_routes)
            )

            st.markdown("---")
            st.subheader("Updated Route Summary")

            a, b, c = st.columns(3)

            a.metric(
                "Total Route Distance",
                f"{total_distance / 1000:.2f} km"
            )

            b.metric(
                "Total Waste",
                f"{total_load:.0f} kg"
            )

            c.metric(
                "Collection Stops",
                len(edited_routes)
            )

            if any(
                edited_routes[
                    edited_routes["truck_id"] == truck
                ]["demand_kg"].sum() > 1000
                for truck in truck_options
            ):
                st.warning(
                    "At least one truck exceeds its 1,000 kg capacity. "
                    "Review the assignments before using these routes."
                )

            if save_clicked:

                calculated.to_csv(EDITED_FILE, index=False)

                st.session_state.editable_routes = (
                    calculated.copy()
                )

                st.success(
                    f"Edited routes saved to: {EDITED_FILE.name}"
                )

            st.subheader("Updated Route Data")

            st.dataframe(
                calculated,
                use_container_width=True,
                hide_index=True
            )

        else:
            for error in errors:
                st.error(error)

    st.markdown("---")

    if EDITED_FILE.exists():
        st.success(
            "A previously saved edited route file is available: "
            "cvrp_routes_edited.csv"
        )

    if st.button("↩️ Restore Original Optimized Routes"):

        st.session_state.editable_routes = pd.read_csv(ROUTE_FILE)

        st.success(
            "Original routes restored in the editor. "
            "Click Save Edited Routes if you want to save this version."
        )

        st.rerun()

# ==================================================
# PAGE 5: METHODOLOGY
# ==================================================
elif page == "Methodology":

    st.header("Project Methodology")

    st.subheader("Technology Used")

    st.markdown("""
    - **Python:** Main programming language.
    - **GeoPandas:** Geospatial data processing.
    - **NetworkX:** Road-network analysis.
    - **Google OR-Tools:** Vehicle routing optimization.
    - **Folium:** Interactive GIS maps.
    - **Streamlit:** Dashboard development.
    """)

    st.subheader("Simulation Parameters")

    assumptions = pd.DataFrame({
        "Parameter": [
            "Study Area",
            "Synthetic Collection Points",
            "Available Trucks",
            "Truck Capacity",
            "Waste Demand",
            "Average Speed",
            "Fuel Efficiency",
            "Diesel Price",
            "CO₂ Emission Factor"
        ],
        "Value": [
            "Yelahanka, Bengaluru",
            "100",
            "3",
            "1,000 kg per truck",
            "10–30 kg per point",
            "20 km/h",
            "4 km/litre",
            "₹105/litre",
            "2.68 kg/litre"
        ]
    })

    st.table(assumptions)

    st.subheader("Optimization Technique")

    st.write(
        "The Capacitated Vehicle Routing Problem (CVRP) "
        "is used to assign collection points to vehicles "
        "while respecting truck capacity and minimizing "
        "total road-network distance."
    )

    st.warning(
        "The collection points and waste demands are simulated. "
        "The baseline is a sequential simulated route, not actual "
        "BBMP operational data. Travel time, fuel and emissions "
        "are estimates based on the stated assumptions."
    )

# ---------------- FOOTER ----------------
st.markdown("---")
st.caption(
    "Smart Waste Collection Route Optimization | "
    "GIS Academic Project | Yelahanka, Bengaluru"
)
