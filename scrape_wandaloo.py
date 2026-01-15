from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import json
import time
import re

def scrape_wandaloo(debug_mode=False):
    """
    Scrapes car data from Wandaloo.com
    Set debug_mode=True to see detailed HTML output for troubleshooting
    """
    brands = [
        "ALFA ROMEO", "AUDI", "BMW", "BYD", "CHERY", "CITROEN", "CUPRA", 
        "DACIA", "DS", "FIAT", "FORD", "GEELY", "HONDA", "HYUNDAI", 
        "JEEP", "KIA", "LAND ROVER", "LEXUS", "MAZDA", "MERCEDES", 
        "MG", "MINI", "MITSUBISHI", "NISSAN", "OPEL", "PEUGEOT", 
        "PORSCHE", "RENAULT", "SEAT", "SKODA", "SUZUKI", "TOYOTA", 
        "VOLKSWAGEN", "VOLVO"
    ]

    base_url = "https://www.wandaloo.com/neuf/"
    all_cars_data = {}

    # Setup Chrome Options with more realistic browser behavior
    options = webdriver.ChromeOptions()
    
    # Comment out headless mode for debugging
    if not debug_mode:
        options.add_argument("--headless=new")
    
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--window-size=1920,1080")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

    print("🚀 Starting Wandaloo Scraper...")
    print("=" * 60)

    # Initialize Driver
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    
    # Avoid detection
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

    try:
        for brand in brands:
            brand_slug = brand.lower().replace(" ", "-")
            url = f"{base_url}{brand_slug}/"
            
            print(f"📡 {brand.ljust(15)} | Visiting: {url} ...", end=" ")
            
            try:
                driver.get(url)
                
                # Wait for the body to actually load (not just the head)
                try:
                    WebDriverWait(driver, 10).until(
                        lambda d: len(d.find_element(By.TAG_NAME, "body").text) > 100
                    )
                except:
                    pass
                
                # Give JavaScript more time to execute
                time.sleep(5)
                
                # Scroll down to trigger lazy loading
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)
                driver.execute_script("window.scrollTo(0, 0);")
                time.sleep(1)
                
                if debug_mode:
                    print("\n--- DEBUG: Body Text Preview ---")
                    body_text = driver.find_element(By.TAG_NAME, "body").text
                    print(f"Body length: {len(body_text)} characters")
                    print(body_text[:500])
                    
                    # Check if we can find prices
                    if "DH" in body_text or "dh" in body_text:
                        print("✓ Found 'DH' in page text")
                        price_lines = [line for line in body_text.split('\n') if 'DH' in line or 'dh' in line]
                        print(f"Lines with prices: {price_lines[:5]}")
                    else:
                        print("✗ No 'DH' found in body text")
                    
                    print("--- End Preview ---\n")
                
                # Try multiple selector strategies
                brand_models = []
                
                # Strategy 0: Wait specifically for price elements to appear
                try:
                    WebDriverWait(driver, 10).until(
                        EC.presence_of_element_located((By.XPATH, "//*[contains(text(), 'DH') or contains(text(), 'dh')]"))
                    )
                    print("✓ Prices loaded ", end="")
                except:
                    print("⚠️ No prices detected ", end="")
                
                # Get all page text for parsing
                page_text = driver.find_element(By.TAG_NAME, "body").text
                
                # Strategy 1: Parse text directly for model-price patterns
                lines = page_text.split('\n')
                i = 0
                while i < len(lines):
                    line = lines[i].strip()
                    
                    # Look for lines with DH
                    if 'DH' in line or 'dh' in line:
                        # Extract price (handle ranges like "515.000 - 566.000 DH")
                        # Take the first price in a range
                        price_match = re.search(r'(\d+(?:[\s.,]\d+)*)\s*(?:-|–)?\s*(?:\d+(?:[\s.,]\d+)*)?\s*(?:DH|dh)', line)
                        if price_match:
                            price_str = price_match.group(1).replace(' ', '').replace('.', '').replace(',', '')
                            try:
                                price = int(price_str)
                                if price > 50000:
                                    # Look backwards for model name (within 5 lines)
                                    for j in range(max(0, i-5), i):
                                        potential_model = lines[j].strip().upper()
                                        if potential_model and len(potential_model) > 2:
                                            # Skip common words
                                            skip_words = ['COMPARER', 'VIDEO', 'PHOTO', 'ACTU', 'OCCASION', 'AVIS', 'NEUF', 'PROMO', 'OFFRES']
                                            if potential_model in skip_words:
                                                continue
                                            if not potential_model.isdigit() and 'DH' not in potential_model:
                                                model_clean = potential_model.replace(brand.upper(), '').strip()
                                                if model_clean and len(model_clean) > 1:
                                                    brand_models.append({
                                                        "model": model_clean,
                                                        "price": price
                                                    })
                                                    break
                            except:
                                pass
                    i += 1
                
                # Strategy 2: Look for specific HTML elements
                selectors_to_try = [
                    "li.achat-item",
                    "div.car-item",
                    "div.vehicle-item",
                    "article.car",
                    "div.listing-item",
                    "div[class*='model']",
                    "a[href*='/neuf/']"
                ]
                
                cards = []
                if not brand_models:
                    for selector in selectors_to_try:
                        cards = driver.find_elements(By.CSS_SELECTOR, selector)
                        if cards:
                            print(f"✓ Found {len(cards)} cards with selector '{selector}'", end=" ")
                            break
                
                if not cards:
                    # Strategy 2: Look for any links with prices
                    all_links = driver.find_elements(By.TAG_NAME, "a")
                    
                    for link in all_links:
                        try:
                            link_text = link.text.strip()
                            
                            # Check if this link contains price info
                            if "DH" in link_text or "dh" in link_text:
                                # Extract model name and price
                                lines = link_text.split('\n')
                                
                                model_name = None
                                price = None
                                
                                for line in lines:
                                    line = line.strip()
                                    
                                    # Look for price
                                    if 'DH' in line or 'dh' in line:
                                        digits = re.findall(r'\d+', line.replace(' ', '').replace('.', ''))
                                        if digits:
                                            price = int(digits[0])
                                    
                                    # Look for model name (non-empty, not just numbers)
                                    elif line and not line.isdigit() and len(line) > 2:
                                        if model_name is None:
                                            model_name = line.upper().replace(brand, "").strip()
                                
                                if model_name and price and price > 50000:
                                    brand_models.append({"model": model_name, "price": price})
                        except:
                            continue
                
                else:
                    # Process the cards we found
                    for card in cards:
                        try:
                            card_text = card.text
                            
                            if not card_text or "DH" not in card_text:
                                continue
                            
                            # Split into lines
                            lines = card_text.split('\n')
                            
                            model_name = None
                            price = None
                            
                            for line in lines:
                                line = line.strip()
                                
                                # Extract price
                                if 'DH' in line or 'dh' in line:
                                    digits = re.findall(r'\d+', line.replace(' ', '').replace('.', ''))
                                    if digits:
                                        price = int(digits[0])
                                
                                # Extract model name
                                elif line and not line.isdigit() and len(line) > 2:
                                    if model_name is None:
                                        # Clean up the model name
                                        clean_name = line.upper()
                                        clean_name = clean_name.replace(brand.upper(), "").strip()
                                        if clean_name:
                                            model_name = clean_name
                            
                            if model_name and price and price > 50000:
                                brand_models.append({"model": model_name, "price": price})
                        
                        except Exception as e:
                            if debug_mode:
                                print(f"\nError processing card: {e}")
                            continue
                
                # Remove duplicates
                unique_models = []
                seen = set()
                for item in brand_models:
                    key = item['model']
                    if key not in seen:
                        unique_models.append(item)
                        seen.add(key)
                
                if unique_models:
                    all_cars_data[brand] = unique_models
                    print(f"✅ Found {len(unique_models)} models")
                else:
                    print("⚠️ No models found")
                
                # Be polite to the server
                time.sleep(2)

            except Exception as e:
                print(f"❌ Error: {e}")
                if debug_mode:
                    import traceback
                    traceback.print_exc()

    finally:
        driver.quit()

    # Save to JSON
    print("-" * 60)
    with open('wandaloo_data.json', 'w', encoding='utf-8') as f:
        json.dump(all_cars_data, f, indent=4, ensure_ascii=False)
    
    total_brands = len(all_cars_data)
    total_models = sum(len(models) for models in all_cars_data.values())
    
    print(f"🎉 Success! Scraped {total_brands} brands with {total_models} total models")
    print(f"📁 Data saved to 'wandaloo_data.json'")

if __name__ == "__main__":
    # Set to True to see detailed debug info, False for clean output
    scrape_wandaloo(debug_mode=False)