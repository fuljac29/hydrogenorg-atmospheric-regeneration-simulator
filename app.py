import streamlit as st
import pandas as pd
import numpy as np

st.set_page_config(
    page_title="HydrogenOrg Atmospheric Regeneration Simulator v0.1",
    page_icon="🌍",
    layout="wide"
)

st.title("HydrogenOrg Atmospheric Regeneration Simulator")
st.caption("Conceptual research prototype v0.1 - Renewable CO2 conversion, O2 recovery and solid carbon output")

st.sidebar.header("Scenario Settings")
scenario_name = st.sidebar.text_input("Scenario name", "Atmospheric Regeneration v0.1")
region = st.sidebar.text_input("Region / test node", "Switzerland")
currency = st.sidebar.selectbox("Currency", ["CHF", "EUR", "USD"], index=0)

st.sidebar.markdown("---")
st.sidebar.header("Layer 1 - Renewable Energy Input")
renewable_power_kw = st.sidebar.number_input("Available renewable power (kW)", min_value=1.0, max_value=100000.0, value=250.0, step=25.0)
operating_hours = st.sidebar.slider("Operating hours per day", min_value=1, max_value=24, value=16, step=1)
electricity_price = st.sidebar.number_input(f"Electricity price ({currency}/kWh)", min_value=0.00, max_value=2.00, value=0.12, step=0.01)
renewable_share = st.sidebar.slider("Renewable electricity share (%)", min_value=0, max_value=100, value=90, step=5)

st.sidebar.markdown("---")
st.sidebar.header("Layer 2 - CO2 Capture")
airflow_m3_h = st.sidebar.number_input("Airflow processed (m3/h)", min_value=10.0, max_value=10000000.0, value=5000.0, step=100.0)
co2_ppm = st.sidebar.slider("Atmospheric CO2 concentration (ppm)", min_value=300, max_value=1000, value=420, step=5)
capture_efficiency = st.sidebar.slider("CO2 capture efficiency (%)", min_value=1, max_value=95, value=55, step=1)
capture_energy_kwh_per_kg = st.sidebar.number_input("CO2 capture energy (kWh/kg CO2)", min_value=0.05, max_value=10.0, value=1.2, step=0.05)

st.sidebar.markdown("---")
st.sidebar.header("Layer 3 - CO2 Conversion")
conversion_pathway = st.sidebar.selectbox("Conversion pathway", ["Electrochemical Reduction", "Plasma-Assisted Splitting", "Thermochemical Conversion", "Hybrid Research Pathway"], index=1)
conversion_efficiency = st.sidebar.slider("CO2 conversion efficiency (%)", min_value=1, max_value=90, value=35, step=1)
conversion_energy_kwh_per_kg = st.sidebar.number_input("Conversion energy (kWh/kg CO2 converted)", min_value=0.1, max_value=50.0, value=8.0, step=0.5)

st.sidebar.markdown("---")
st.sidebar.header("Layer 4 - Solid Carbon Product")
carbon_product = st.sidebar.selectbox("Target carbon output", ["Carbon Black", "Graphene-like Material", "Nanotube-like Structures", "Mixed Solid Carbon"], index=0)
material_quality_factor = st.sidebar.slider("Material quality factor (%)", min_value=5, max_value=95, value=40, step=5)
material_value = st.sidebar.number_input(f"Estimated material value ({currency}/kg solid carbon)", min_value=0.0, max_value=10000.0, value=2.5, step=0.5)

st.sidebar.markdown("---")
st.sidebar.header("Layer 5 - Environmental Impact")
filter_residue_kg_day = st.sidebar.number_input("Filter / sorbent residue (kg/day)", min_value=0.0, max_value=10000.0, value=2.0, step=0.5)
water_use_l_per_kg_co2 = st.sidebar.number_input("Water use (liters/kg CO2 processed)", min_value=0.0, max_value=100.0, value=0.8, step=0.1)

st.sidebar.markdown("---")
st.sidebar.caption("Conceptual research simulator. Not an engineering-certified, environmental-certified or investment-certified model.")

CO2_KG_PER_M3_AT_420PPM = 0.00076
CO2_TO_CARBON_MASS_FRACTION = 12.01 / 44.01
CO2_TO_OXYGEN_MASS_FRACTION = 32.00 / 44.01
O2_DENSITY_KG_M3 = 1.429

co2_kg_per_m3 = CO2_KG_PER_M3_AT_420PPM * (co2_ppm / 420)
daily_energy_available = renewable_power_kw * operating_hours
renewable_energy_kwh = daily_energy_available * (renewable_share / 100)

air_processed_day = airflow_m3_h * operating_hours
co2_available_kg_day = air_processed_day * co2_kg_per_m3
co2_captured_kg_day = co2_available_kg_day * (capture_efficiency / 100)
capture_energy_kwh_day = co2_captured_kg_day * capture_energy_kwh_per_kg

co2_converted_kg_day = co2_captured_kg_day * (conversion_efficiency / 100)
conversion_energy_kwh_day = co2_converted_kg_day * conversion_energy_kwh_per_kg
total_required_energy = capture_energy_kwh_day + conversion_energy_kwh_day

energy_limited_factor = min(daily_energy_available / total_required_energy, 1.0) if total_required_energy > 0 else 0

co2_captured_effective = co2_captured_kg_day * energy_limited_factor
co2_converted_effective = co2_converted_kg_day * energy_limited_factor
capture_energy_effective = capture_energy_kwh_day * energy_limited_factor
conversion_energy_effective = conversion_energy_kwh_day * energy_limited_factor
total_energy_used = capture_energy_effective + conversion_energy_effective

theoretical_carbon_kg_day = co2_converted_effective * CO2_TO_CARBON_MASS_FRACTION
solid_carbon_kg_day = theoretical_carbon_kg_day * (material_quality_factor / 100)
low_grade_carbon_kg_day = max(theoretical_carbon_kg_day - solid_carbon_kg_day, 0)
o2_released_kg_day = co2_converted_effective * CO2_TO_OXYGEN_MASS_FRACTION
o2_released_m3_day = o2_released_kg_day / O2_DENSITY_KG_M3

electricity_cost_day = total_energy_used * electricity_price
material_revenue_day = solid_carbon_kg_day * material_value
net_value_day = material_revenue_day - electricity_cost_day

water_use_l_day = co2_captured_effective * water_use_l_per_kg_co2
co2_conversion_ratio = (co2_converted_effective / co2_captured_effective * 100) if co2_captured_effective else 0

risk_score = 0
risk_score += 20 if renewable_share < 50 else 5
risk_score += 20 if conversion_energy_kwh_per_kg > 15 else 8
risk_score += 15 if filter_residue_kg_day > 10 else 5
risk_score += 15 if water_use_l_per_kg_co2 > 5 else 5
risk_score = min(risk_score, 100)

st.subheader(scenario_name)
st.caption(f"Region / node: {region}")

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("CO2 captured", f"{co2_captured_effective:.1f} kg/day")
c2.metric("CO2 converted", f"{co2_converted_effective:.1f} kg/day")
c3.metric("O2 released", f"{o2_released_kg_day:.1f} kg/day")
c4.metric("Solid carbon", f"{solid_carbon_kg_day:.2f} kg/day")
c5.metric("Energy used", f"{total_energy_used:.0f} kWh/day")

tabs = st.tabs(["Overview", "Layer 1 Energy", "Layer 2 CO2 Capture", "Layer 3 Conversion", "Layer 4 Carbon Output", "Layer 5 Environmental Impact", "Roadmap"])

with tabs[0]:
    st.subheader("System Overview")
    overview = pd.DataFrame({
        "Layer": ["Layer 1", "Layer 2", "Layer 3", "Layer 4", "Layer 5"],
        "Module": ["Renewable Energy Input", "CO2 Capture", "CO2 Conversion", "Solid Carbon Recovery", "Environmental Impact"],
        "Key Output": [
            f"{daily_energy_available:.0f} kWh/day available",
            f"{co2_captured_effective:.1f} kg/day captured",
            f"{co2_converted_effective:.1f} kg/day converted",
            f"{solid_carbon_kg_day:.2f} kg/day usable material",
            f"Risk score {risk_score}/100"
        ],
        "Status": ["Prototype active", "Prototype active", "Prototype active", "Conceptual", "Conceptual"]
    })
    st.dataframe(overview, use_container_width=True)

    flow = pd.DataFrame({
        "Flow": ["CO2 Available", "CO2 Captured", "CO2 Converted", "Solid Carbon", "O2 Released"],
        "kg/day": [co2_available_kg_day, co2_captured_effective, co2_converted_effective, solid_carbon_kg_day, o2_released_kg_day]
    }).set_index("Flow")
    st.bar_chart(flow)

    if energy_limited_factor < 1:
        st.warning(f"Energy limitation detected. Only {energy_limited_factor*100:.1f}% of the theoretical process can run with current energy availability.")
    else:
        st.success("Available energy is sufficient for the selected capture and conversion assumptions.")

with tabs[1]:
    st.subheader("Layer 1 - Renewable Energy Input")
    l1 = pd.DataFrame({
        "Parameter": ["Available renewable power", "Operating hours", "Total daily energy", "Renewable share", "Renewable energy", "Electricity price", "Electricity cost"],
        "Value": [f"{renewable_power_kw:.1f} kW", f"{operating_hours} h/day", f"{daily_energy_available:.1f} kWh/day", f"{renewable_share} %", f"{renewable_energy_kwh:.1f} kWh/day", f"{electricity_price:.2f} {currency}/kWh", f"{electricity_cost_day:.2f} {currency}/day"]
    })
    st.dataframe(l1, use_container_width=True)

with tabs[2]:
    st.subheader("Layer 2 - CO2 Capture")
    l2 = pd.DataFrame({
        "Parameter": ["Airflow processed", "CO2 concentration", "Air processed per day", "CO2 available", "Capture efficiency", "CO2 captured", "Capture energy"],
        "Value": [f"{airflow_m3_h:,.0f} m3/h", f"{co2_ppm} ppm", f"{air_processed_day:,.0f} m3/day", f"{co2_available_kg_day:.1f} kg/day", f"{capture_efficiency} %", f"{co2_captured_effective:.1f} kg/day", f"{capture_energy_effective:.1f} kWh/day"]
    })
    st.dataframe(l2, use_container_width=True)

with tabs[3]:
    st.subheader("Layer 3 - CO2 Conversion")
    l3 = pd.DataFrame({
        "Parameter": ["Conversion pathway", "Conversion efficiency", "CO2 converted", "Conversion energy per kg", "Daily conversion energy", "Conversion ratio"],
        "Value": [conversion_pathway, f"{conversion_efficiency} %", f"{co2_converted_effective:.1f} kg/day", f"{conversion_energy_kwh_per_kg:.1f} kWh/kg CO2", f"{conversion_energy_effective:.1f} kWh/day", f"{co2_conversion_ratio:.1f} % of captured CO2"]
    })
    st.dataframe(l3, use_container_width=True)

with tabs[4]:
    st.subheader("Layer 4 - Solid Carbon and O2 Recovery")
    l4 = pd.DataFrame({
        "Parameter": ["Target carbon product", "Material quality factor", "Theoretical carbon output", "Usable solid carbon", "Low-grade carbon residue", "O2 released", "O2 released volume", "Material value", "Material revenue"],
        "Value": [carbon_product, f"{material_quality_factor} %", f"{theoretical_carbon_kg_day:.2f} kg/day", f"{solid_carbon_kg_day:.2f} kg/day", f"{low_grade_carbon_kg_day:.2f} kg/day", f"{o2_released_kg_day:.2f} kg/day", f"{o2_released_m3_day:.2f} m3/day", f"{material_value:.2f} {currency}/kg", f"{material_revenue_day:.2f} {currency}/day"]
    })
    st.dataframe(l4, use_container_width=True)

with tabs[5]:
    st.subheader("Layer 5 - Environmental Impact")
    l5 = pd.DataFrame({
        "Indicator": ["CO2 captured", "CO2 converted", "O2 recovered", "Solid carbon recovered", "Water use", "Filter / sorbent residue", "Electricity cost", "Material revenue", "Net daily value", "Environmental risk score"],
        "Value": [f"{co2_captured_effective:.1f} kg/day", f"{co2_converted_effective:.1f} kg/day", f"{o2_released_kg_day:.1f} kg/day", f"{solid_carbon_kg_day:.2f} kg/day", f"{water_use_l_day:.1f} liters/day", f"{filter_residue_kg_day:.1f} kg/day", f"{electricity_cost_day:.2f} {currency}/day", f"{material_revenue_day:.2f} {currency}/day", f"{net_value_day:.2f} {currency}/day", f"{risk_score}/100"]
    })
    st.dataframe(l5, use_container_width=True)

    if risk_score < 35:
        st.success("Environmental risk score is low for the selected conceptual assumptions.")
    elif risk_score < 65:
        st.info("Environmental risk score is moderate. Energy source, residues and water use should be optimized.")
    else:
        st.warning("Environmental risk score is high. Review energy intensity, residue handling and water use assumptions.")

with tabs[6]:
    st.subheader("Development Roadmap")
    roadmap = pd.DataFrame({
        "Version": ["v0.1", "v0.2", "v0.3", "v0.4", "v1.0"],
        "Focus": [
            "CO2 capture, conversion, O2 and solid carbon mass balance",
            "Material pathway comparison: carbon black, nanotubes, graphene-like outputs",
            "Energy optimization and renewable source comparison",
            "Environmental lifecycle indicators and residue management",
            "Public research demo with documentation and scenario database"
        ],
        "Status": ["Current", "Next", "Planned", "Planned", "Planned"]
    })
    st.dataframe(roadmap, use_container_width=True)

export = pd.DataFrame({
    "Scenario": [scenario_name],
    "Region": [region],
    "CO2 captured kg/day": [co2_captured_effective],
    "CO2 converted kg/day": [co2_converted_effective],
    "O2 released kg/day": [o2_released_kg_day],
    "Solid carbon kg/day": [solid_carbon_kg_day],
    "Energy used kWh/day": [total_energy_used],
    "Electricity cost day": [electricity_cost_day],
    "Material revenue day": [material_revenue_day],
    "Net value day": [net_value_day],
    "Risk score": [risk_score]
})

st.download_button(
    "Download scenario summary CSV",
    export.to_csv(index=False).encode("utf-8"),
    "hydrogenorg_atmospheric_regeneration_v01_summary.csv",
    "text/csv"
)