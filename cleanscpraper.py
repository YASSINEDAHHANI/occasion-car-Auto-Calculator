import json
import re
from datetime import datetime

def is_valid_car_model(model_name, brand):
    """
    Determine if a model name is actually a car model or junk data
    """
    model = model_name.upper().strip()
    
    # Skip if too long (descriptions)
    if len(model) > 50:
        return False
    
    # Skip models that contain other brand names (cross-brand pollution)
    other_brands = ['KIA', 'HYUNDAI', 'HONDA', 'TOYOTA', 'NISSAN', 'MAZDA', 
                   'FORD', 'OPEL', 'RENAULT', 'PEUGEOT', 'CITROEN', 'FIAT',
                   'BMW', 'AUDI', 'MERCEDES', 'VOLKSWAGEN', 'VOLVO', 'LEXUS',
                   'JEEP', 'LAND ROVER', 'PORSCHE', 'ALFA ROMEO', 'APRILIA']
    
    for other_brand in other_brands:
        if other_brand != brand.upper() and other_brand in model:
            return False
    
    # Skip common junk patterns
    junk_patterns = [
        r'EST UN CONSTRUCTEUR',
        r'RÉPONDRE',
        r'RÉPONSE',
        r'VOITURES NEUVES',
        r'MOTOS NEUVES',
        r'PRIX PUBLIC',
        r'HORS FRAIS',
        r'NOUVEAUTÉ',
        r'ESSAI',
        r'ACTU',
        r'SALON',
        r'INÉDIT',
        r'CONTINUER',
        r'^ZEEKR$',
        r'COMPARER',
        r'VIDEO',
        r'PHOTO',
        r'OCCASION',
        r'AVIS',
        r'VIDÉOS',
        r'KM$',
        r'^\d+\s+\d+',
        r'INTERNATIONALE',
        r'MAROC$',
        r'ROX 01',
        r'X-ADV',
        r'RS$',
        r'SEAL U PHEV',
        r'CRDI.*DCT.*ACTIVE',
        r'DM-I.*CONFORT'
    ]
    
    for pattern in junk_patterns:
        if re.search(pattern, model):
            return False
    
    # Skip engine specifications (they have CV and CH patterns)
    if re.search(r'\d+\s*CV\s*\d+\s*CH', model):
        return False
    
    # Skip if starts with engine type
    if re.match(r'^(DIESEL|ESSENCE|ELECTRIQUE|HYBRIDE)', model):
        return False
    
    # Skip if it's mostly a year pattern
    if re.search(r'20\d{2}\s*•', model):
        return False
    
    # Must have at least one letter
    if not re.search(r'[A-Z]', model):
        return False
    
    return True

def clean_wandaloo_data(input_file='wandaloo_data.json', output_file='wandaloo_data_clean.json'):
    """
    Clean the scraped Wandaloo data to remove junk and keep only valid car models
    """
    print("🧹 Starting data cleaning...")
    print("=" * 60)
    
    # Load the raw data
    with open(input_file, 'r', encoding='utf-8') as f:
        raw_data = json.load(f)
    
    cleaned_data = {
        "scrape_date": datetime.now().strftime("%Y-%m-%d"),
        "cars": []
    }
    
    total_before = 0
    total_after = 0
    
    for brand, models in raw_data.items():
        print(f"📡 {brand.ljust(15)} | Before: {len(models):3d}", end=" ")
        
        cleaned_models = []
        for item in models:
            model_name = item['model']
            price = item['price']
            
            # Validate the model name
            if is_valid_car_model(model_name, brand):
                # Clean up the model name further
                clean_name = model_name.strip()
                
                # Add to cleaned data with assumed current year
                cleaned_models.append({
                    "brand": brand,
                    "model": clean_name,
                    "year": 2026,
                    "price": price
                })
        
        total_before += len(models)
        total_after += len(cleaned_models)
        
        # Only add brands that have at least one valid model
        if cleaned_models:
            cleaned_data["cars"].extend(cleaned_models)
            print(f"→ After: {len(cleaned_models):3d} ✅")
        else:
            print(f"→ After: 0 ⚠️ (no valid models)")
    
    # Add total count
    cleaned_data["total_cars"] = len(cleaned_data["cars"])
    
    # Save cleaned data
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(cleaned_data, f, indent=2, ensure_ascii=False)
    
    print("-" * 60)
    print(f"📊 Summary:")
    print(f"   Total entries before: {total_before}")
    print(f"   Total entries after:  {total_after}")
    print(f"   Removed: {total_before - total_after} ({100*(total_before-total_after)/total_before:.1f}%)")
    print(f"   Brands with data: {len(set(car['brand'] for car in cleaned_data['cars']))}")
    print(f"\n💾 Cleaned data saved to '{output_file}'")
    print(f"🎉 Done! You now have {total_after} clean car entries")
    
    return cleaned_data

def preview_cleaned_data(file='wandaloo_data_clean.json', samples_per_brand=3):
    """
    Preview some cleaned data to verify quality
    """
    with open(file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    print("\n" + "=" * 60)
    print("📋 PREVIEW OF CLEANED DATA")
    print("=" * 60)
    
    # Group by brand
    by_brand = {}
    for car in data['cars']:
        brand = car['brand']
        if brand not in by_brand:
            by_brand[brand] = []
        by_brand[brand].append(car)
    
    # Show samples from each brand
    for brand in sorted(by_brand.keys()):
        cars = by_brand[brand]
        print(f"\n{brand} ({len(cars)} models):")
        for car in cars[:samples_per_brand]:
            print(f"  • {car['model']}: {car['price']:,} Dhs ({car['year']})")

if __name__ == "__main__":
    # Clean the data
    cleaned = clean_wandaloo_data()
    
    # Preview the results
    preview_cleaned_data()