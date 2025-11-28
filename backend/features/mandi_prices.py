# backend/features/mandi_prices.py

import requests
import json
import os
from backend import config

def to_int_safely(value):
    """Safely converts a value to an integer, returning 0 on failure."""
    if value is None: return 0
    try:
        return int(float(value))
    except (ValueError, TypeError):
        return 0

def load_all_states_mandis():
    """Load comprehensive mandi data for all Indian states."""
    try:
        # Try multiple paths to find the JSON file
        current_dir = os.path.dirname(os.path.abspath(__file__))
        possible_paths = [
            os.path.join(current_dir, "data", "all_states_mandis.json"),  # /backend/features/data/
            os.path.join(current_dir, "..", "data", "all_states_mandis.json"),  # /backend/data/
        ]
        
        for file_path in possible_paths:
            if os.path.exists(file_path):
                with open(file_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
        
        # If file not found in any location
        print(f"Error: all_states_mandis.json not found. Tried paths: {possible_paths}")
        return None
    except Exception as e:
        print(f"Error loading all_states_mandis.json: {e}")
        return None

def normalize_state_name(state: str):
    """Normalize state name to match JSON keys (replace spaces/special chars with underscores)."""
    return state.lower().replace(" ", "_").replace("-", "_").strip()

def get_mandi_data_for_state(state: str):
    """Get mandi and commodity data for a specific state from local JSON."""
    data = load_all_states_mandis()
    if not data:
        return None, None
    
    # Normalize input state name
    state_key = normalize_state_name(state)
    state_lower = state.lower().strip()
    
    # Try exact key match first
    if state_key in data.get("states", {}):
        state_data = data["states"][state_key]
        return state_data, data.get("commodity_prices", {})
    
    # Try to find by state name (case-insensitive)
    for key, state_data in data.get("states", {}).items():
        if state_data.get("name", "").lower() == state_lower:
            return state_data, data.get("commodity_prices", {})
    
    # Debug: print available states for troubleshooting
    available_states = [state_data.get("name", key) for key, state_data in data.get("states", {}).items()]
    print(f"State '{state}' not found. Available states: {available_states}")
    
    return None, None

def get_live_prices_for_commodity(state: str, commodity: str):
    """
    Retrieves mandi prices from local comprehensive state database.
    Falls back to live data.gov.in API if available.
    """
    # First try to get data from local all_states_mandis.json
    state_data, commodity_prices = get_mandi_data_for_state(state)
    
    if state_data and commodity_prices:
        # Extract mandi information
        mandis = state_data.get("major_mandis", [])
        commodity_key = commodity.lower()
        
        # Get commodity price from database
        commodity_price = commodity_prices.get(commodity_key, {})
        
        if not mandis:
            return {
                "error": f"No mandi information found for {state}.",
                "state": state,
                "commodity": commodity
            }
        
        # Format mandi data with prices
        # Include all mandis, but show commodity availability
        formatted_mandis = []
        for mandi in mandis:
            # Check if this mandi sells the commodity
            mandi_crops = mandi.get("crops", [])
            sells_commodity = any(crop.lower() == commodity.lower() or commodity.lower() in crop.lower() for crop in mandi_crops)
            
            formatted_mandis.append({
                "district": mandi.get("district", "N/A"),
                "market_name": mandi.get("name", "N/A"),
                "contact": mandi.get("contact", "N/A"),
                "crops_available": mandi.get("crops", []),
                "sells_this_commodity": sells_commodity,
                "modal_price": commodity_price.get("avg", 0),
                "min_price": commodity_price.get("min", 0),
                "max_price": commodity_price.get("max", 0),
                "unit": commodity_price.get("unit", "per quintal")
            })
        
        if formatted_mandis:
            # Sort by whether they sell this commodity, then by price (descending)
            formatted_mandis.sort(key=lambda x: (not x["sells_this_commodity"], -x["modal_price"]))
            
            # Get count of mandis that sell this commodity
            mandis_with_commodity = sum(1 for m in formatted_mandis if m["sells_this_commodity"])
            
            best_mandi = next((m for m in formatted_mandis if m["sells_this_commodity"]), formatted_mandis[0])
            
            summary = (
                f"📈 Market rates for {commodity.title()} in {state_data.get('name')} - "
                f"Min: ₹{commodity_price.get('min', 0)}/{commodity_price.get('unit', 'quintal')}, "
                f"Max: ₹{commodity_price.get('max', 0)}/{commodity_price.get('unit', 'quintal')}, "
                f"Avg: ₹{commodity_price.get('avg', 0)}/{commodity_price.get('unit', 'quintal')}. "
                f"{mandis_with_commodity} out of {len(formatted_mandis)} mandis sell {commodity.title()}"
            )
            
            return {
                "query": {
                    "state": state_data.get("name"),
                    "commodity": commodity,
                    "source": "Comprehensive India Mandi Database (Local)"
                },
                "summary": summary,
                "commodity_prices": {
                    "min": commodity_price.get("min", 0),
                    "max": commodity_price.get("max", 0),
                    "avg": commodity_price.get("avg", 0),
                    "unit": commodity_price.get("unit", "per quintal")
                },
                "mandis": formatted_mandis
            }
    
    # Fallback: Try live API if local data not found
    print(f"Local mandi data not found for {state}, trying live API...")
    return get_live_prices_api_fallback(state, commodity)

def get_live_prices_api_fallback(state: str, commodity: str):
    """
    Fallback: Retrieves and processes live mandi prices from data.gov.in,
    implementing sorting and summary logic as per the user's plan.
    """
    api_key = getattr(config, 'DATA_GOV_API_KEY', None)
    
    # If no API key, return a helpful message instead of error
    if not api_key:
        print(f"No DATA_GOV_API_KEY configured. Cannot fetch live prices for {commodity} in {state}.")
        return {
            "error": f"Live price data unavailable for {commodity} in {state}. Please check back later or use the local mandi database.",
            "state": state,
            "commodity": commodity,
            "info": "To enable live prices, configure DATA_GOV_API_KEY in backend/config.py"
        }
    
    api_url = "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070"
    
    params = {
        "api-key": api_key,
        "format": "json",
        "offset": "0",
        "limit": "500", # Get more records to find the best price
        "filters[state]": state.title(),
        "filters[commodity]": commodity.title()
    }

    try:
        response = requests.get(api_url, params=params, timeout=20)
        response.raise_for_status()
        data = response.json()
        
        records = data.get("records", [])
        if not records:
            return {"error": f"No live prices found for {commodity} in {state}. The market may be closed or data not reported today."}
            
        # --- 1. Filtering and Cleaning Logic ---
        processed_prices = []
        for record in records:
            modal_price = to_int_safely(record.get("modal_price"))
            # Only include records that have a valid price
            if modal_price > 0:
                processed_prices.append({
                    "district": record.get("district", "N/A"),
                    "market_name": record.get("market", "N/A"),
                    "modal_price": modal_price,
                    "arrival_date": record.get("arrival_date", "N/A")
                })
        
        if not processed_prices:
             return {"error": f"Price data for {commodity} in {state} is currently not available (all prices reported as 0)."}

        # --- 2. Sorting Logic (as per your plan) ---
        # Sort the list of prices from highest to lowest modal_price
        processed_prices.sort(key=lambda x: x["modal_price"], reverse=True)

        # --- 3. Price Insights / Summary Logic (as per your plan) ---
        best_mandi = processed_prices[0]
        summary = (
            f"📈 Best rate for {commodity.title()} in {state.title()} today is "
            f"₹{best_mandi['modal_price']}/quintal at {best_mandi['market_name']}."
        )

        return {
            "query": {
                "state": state,
                "commodity": commodity,
                "source": "data.gov.in (Agmarknet)"
            },
            "summary": summary, # <-- YOUR SUMMARY INSIGHT!
            "prices": processed_prices # <-- YOUR SORTED LIST!
        }

    except requests.exceptions.RequestException as e:
        print(f"Live Mandi API Error: {e}")
        return {"error": "Could not connect to the live mandi price service."}

        