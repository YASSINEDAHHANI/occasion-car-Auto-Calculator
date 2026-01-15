import datetime

def calculate_car_value():
    print("--- Remark Auto Car Valuation Calculator ---")
    
    try:
        # 1. Inputs
        initial_price = float(input("Enter the price of the car when NEW (in Dhs): "))
        model_year = int(input("Enter the Model Year (e.g., 2015): "))
        mileage = float(input("Enter the current Mileage (in Km): "))
        
        # Get current year automatically, or set manually if needed
        current_year = datetime.date.today().year
        
        # 2. Logic: Age Depreciation
        years_elapsed = current_year - model_year
        
        # Calculate values based on fixed percentages of the INITIAL price
        value_first_year_loss = initial_price * 0.05       # 5%
        value_subsequent_year_loss = initial_price * 0.025 # 2.5%
        
        age_depreciation = 0
        
        if years_elapsed >= 1:
            # First year is always 5%
            age_depreciation += value_first_year_loss
            
            # Remaining years are 2.5% each
            remaining_years = years_elapsed - 1
            age_depreciation += (remaining_years * value_subsequent_year_loss)
        
        # 3. Logic: Mileage Depreciation
        # Rate: 0.20 Dhs per Km
        mileage_depreciation = mileage * 0.20
        
        # 4. Final Calculation
        total_loss = age_depreciation + mileage_depreciation
        estimated_value = initial_price - total_loss
        
        # 5. Output Results
        print("\n" + "="*40)
        print(f"📊 Valuation Results for {model_year} Model")
        print("="*40)
        print(f"💰 Initial New Price:    {initial_price:,.2f} Dhs")
        print("-" * 40)
        print(f"📉 Depreciation (Age):   -{age_depreciation:,.2f} Dhs")
        print(f"   • Age: {years_elapsed} years")
        print(f"   • 1st Year (5%): {value_first_year_loss:,.2f} Dhs")
        print(f"   • Next {years_elapsed-1} Years (2.5%): {age_depreciation - value_first_year_loss:,.2f} Dhs")
        print("-" * 40)
        print(f"🛣️ Depreciation (Km):    -{mileage_depreciation:,.2f} Dhs")
        print(f"   • Distance: {mileage:,.0f} km")
        print(f"   • Rate: 0.20 Dhs/km")
        print("="*40)
        print(f"🏷️  TRUE ESTIMATED VALUE:  {estimated_value:,.2f} Dhs")
        print("="*40)

    except ValueError:
        print("\n❌ Error: Please enter valid numbers (no letters or special characters).")

if __name__ == "__main__":
    calculate_car_value()