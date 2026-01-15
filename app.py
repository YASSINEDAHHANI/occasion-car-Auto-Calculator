import streamlit as st
import datetime
import json
from pathlib import Path

# --- Page Config ---
st.set_page_config(page_title="Remark Auto Calculator", page_icon="🚗", layout="centered")

# --- Load Car Database ---
@st.cache_data
def load_car_database():
    """Load the car database from JSON file"""
    json_path = Path("wandaloo_data_clean.json")
    if json_path.exists():
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            return data.get('cars', [])
    return []

# --- Logic Function ---
def calculate_value(initial_price, model_year, current_year, mileage):
    years_elapsed = current_year - model_year
    
    if years_elapsed < 0:
        return None, "Error: Model year cannot be in the future."

    # First year drops 5% of INITIAL price
    value_first_year_loss = initial_price * 0.05
    
    # Subsequent years drop 2.5% of INITIAL price
    value_subsequent_year_loss = initial_price * 0.025
    
    age_depreciation = 0
    if years_elapsed >= 1:
        age_depreciation += value_first_year_loss
        remaining_years = years_elapsed - 1
        age_depreciation += (remaining_years * value_subsequent_year_loss)
    
    # Mileage Depreciation (0.20 Dhs per Km)
    mileage_depreciation = mileage * 0.20
    
    # Totals
    total_loss = age_depreciation + mileage_depreciation
    estimated_value = initial_price - total_loss
    
    return {
        "years_elapsed": years_elapsed,
        "age_depreciation": age_depreciation,
        "mileage_depreciation": mileage_depreciation,
        "total_loss": total_loss,
        "estimated_value": max(0, estimated_value)
    }, None

# --- UI Layout ---
st.title("🚗 Remark Auto Valuation")
st.markdown("Calculate the **real market value** using the Remark Auto formula.")

# Load database
car_database = load_car_database()

if not car_database:
    st.warning("⚠️ Car database not found. Please run the scraper first to generate 'wandaloo_data_clean.json'")
    st.info("Run: `python clean_data.py`")
    st.stop()

# Extract unique values for dropdowns
brands = sorted(list(set(car['brand'] for car in car_database)))

# --- Selection Interface ---
st.markdown("### 📋 Select Your Car")

col1, col2 = st.columns(2)

with col1:
    selected_brand = st.selectbox("Brand", [""] + brands + ["⚙️ Other (Manual Entry)"], key="brand")

with col2:
    if selected_brand and selected_brand != "⚙️ Other (Manual Entry)":
        models = sorted(list(set(car['model'] for car in car_database if car['brand'] == selected_brand)))
        model_options = [""] + models + ["➕ Add New Model"]
        selected_model = st.selectbox("Model", model_options, key="model")
    elif selected_brand == "⚙️ Other (Manual Entry)":
        selected_model = "➕ Add New Model"
    else:
        selected_model = st.selectbox("Model", ["Select brand first"], disabled=True)

# Manual entry for brand/model
manual_brand = None
manual_model = None

if selected_brand == "⚙️ Other (Manual Entry)":
    manual_brand = st.text_input("Enter Brand Name", placeholder="e.g., TESLA, BYD, etc.")
    manual_model = st.text_input("Enter Model Name", placeholder="e.g., MODEL 3, SEAL, etc.")
    selected_brand = manual_brand if manual_brand else None
    selected_model = manual_model if manual_model else None

if selected_model == "➕ Add New Model":
    manual_model = st.text_input("Enter Model Name", placeholder="e.g., PANDA, 500X, etc.")
    selected_model = manual_model if manual_model else None

# Year and Price Selection
if selected_brand and selected_model:
    # Get available options for this brand+model
    available_options = [
        car for car in car_database 
        if car['brand'] == selected_brand and car['model'] == selected_model
    ]
    
    # Set defaults from database or allow manual entry
    default_year = datetime.date.today().year
    default_price = 200000
    
    if available_options:
        # Use the most recent year's data as default
        latest_car = max(available_options, key=lambda x: x['year'])
        default_year = latest_car['year']
        default_price = latest_car['price']
        
        st.success(f"✓ Found in database: {latest_car['year']} model at {latest_car['price']:,} Dhs")
        
        # Show all available options if multiple
        if len(available_options) > 1:
            with st.expander("📋 View all available years for this model"):
                for car in sorted(available_options, key=lambda x: x['year'], reverse=True):
                    st.write(f"• {car['year']}: {car['price']:,} Dhs")
    else:
        st.info("ℹ️ This model not found in database - please enter details manually")
    
    st.markdown("### 🔧 Car Details (Editable)")
    
    col3, col4 = st.columns(2)
    
    with col3:
        model_year = st.number_input(
            "Model Year", 
            min_value=1990,
            max_value=datetime.date.today().year + 1,
            value=default_year,
            step=1,
            help="The year your car was manufactured"
        )
    
    with col4:
        initial_price = st.number_input(
            "Original New Price (Dhs)", 
            min_value=0, 
            value=default_price,
            step=1000,
            format="%d",
            help="The price when the car was brand new"
        )
    
    col5, col6 = st.columns(2)
    
    with col5:
        mileage = st.number_input(
            "Current Mileage (Km)", 
            min_value=0, 
            value=0,
            step=1000,
            format="%d",
            help="Enter your car's current mileage"
        )
    
    with col6:
        calc_year = st.number_input(
            "Calculation Year", 
            value=datetime.date.today().year, 
            step=1,
            help="Usually the current year"
        )
    
    # Calculate Button
    if st.button("Calculate Value", type="primary", use_container_width=True):
        results, error = calculate_value(initial_price, model_year, calc_year, mileage)
        
        if error:
            st.error(error)
        else:
            st.markdown("---")
            
            # Display Big Result
            est_value = max(0, results['estimated_value'])
            st.markdown(
                f"<h2 style='text-align: center; color: #4CAF50;'>Estimated Value: {est_value:,.0f} Dhs</h2>", 
                unsafe_allow_html=True
            )
            st.markdown(
                f"<p style='text-align: center; color: #666;'>Total Depreciation: -{results['total_loss']:,.0f} Dhs</p>", 
                unsafe_allow_html=True
            )
            
            st.markdown("---")
            
            # Detailed Breakdown
            c1, c2 = st.columns(2)
            
            with c1:
                st.info("📉 **Age Depreciation**")
                st.write(f"**Amount:** -{results['age_depreciation']:,.0f} Dhs")
                st.write(f"**Age:** {results['years_elapsed']} Years")
                st.caption("5% for 1st year, 2.5% for others")
            
            with c2:
                st.warning("🛣️ **Mileage Depreciation**")
                st.write(f"**Amount:** -{results['mileage_depreciation']:,.0f} Dhs")
                st.write(f"**Distance:** {mileage:,.0f} Km")
                st.caption("0.20 Dhs per Km")

# Footer
st.markdown("---")
st.markdown(
    f"<p style='text-align: center; color: #999; font-size: 12px;'>"
    f"Database contains {len(car_database)} cars from {len(brands)} brands"
    f"</p>", 
    unsafe_allow_html=True
)