# backend/features/crop_info.py

import json

def load_crops_data():
    """Load comprehensive crop database."""
    try:
        with open('backend/data/crops_master.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {"crops": {}}

def load_farm_holdings_data():
    """Load farm holdings and land use information."""
    try:
        with open('backend/data/farm_holdings.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def load_mandi_info_data():
    """Load mandi and commodity information."""
    try:
        with open('backend/data/mandi_info.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def get_crop_info(crop_name: str):
    """Get detailed information about a specific crop."""
    crops_data = load_crops_data()
    crop = crops_data.get("crops", {}).get(crop_name.lower())
    
    if crop:
        return {
            "status": "success",
            "crop": crop_name.title(),
            "details": crop
        }
    else:
        return {
            "status": "error",
            "message": f"Crop '{crop_name}' not found in database"
        }

def get_all_crops():
    """Get list of all crops in database."""
    crops_data = load_crops_data()
    crop_list = list(crops_data.get("crops", {}).keys())
    
    return {
        "status": "success",
        "total_crops": len(crop_list),
        "crops": crop_list
    }

def get_farm_holdings_info():
    """Get information about different farm holding categories."""
    holdings_data = load_farm_holdings_data()
    
    return {
        "status": "success",
        "farm_holdings": holdings_data.get("farm_holdings_reference", {}),
        "land_use_patterns": holdings_data.get("land_use_patterns", {}),
        "irrigation_practices": holdings_data.get("irrigation_practices", {})
    }

def get_mandi_info(state: str = None):
    """Get mandi information by state or all."""
    mandi_data = load_mandi_info_data()
    
    if state:
        state_data = mandi_data.get("states_and_mandis", {}).get(state.lower())
        if state_data:
            return {
                "status": "success",
                "state": state.title(),
                "data": state_data
            }
        else:
            return {
                "status": "error",
                "message": f"State '{state}' not found in mandi database"
            }
    else:
        return {
            "status": "success",
            "states": list(mandi_data.get("states_and_mandis", {}).keys()),
            "commodity_info": mandi_data.get("commodity_info", {})
        }

def search_crops_by_season(season: str):
    """Search crops by season (Kharif, Rabi, Zaid, Year Round)."""
    crops_data = load_crops_data()
    matching_crops = []
    
    for crop_name, crop_info in crops_data.get("crops", {}).items():
        if season.lower() in crop_info.get("season", "").lower():
            matching_crops.append({
                "name": crop_name.title(),
                "season": crop_info.get("season"),
                "sowing": crop_info.get("sowing_month"),
                "harvest": crop_info.get("harvest_month")
            })
    
    return {
        "status": "success",
        "season": season,
        "matching_crops": matching_crops,
        "count": len(matching_crops)
    }

def search_crops_by_state(state: str):
    """Search crops suitable for a specific state."""
    crops_data = load_crops_data()
    matching_crops = []
    
    for crop_name, crop_info in crops_data.get("crops", {}).items():
        suitable_states = crop_info.get("suitable_states", [])
        if any(s.lower() == state.lower() for s in suitable_states):
            matching_crops.append({
                "name": crop_name.title(),
                "season": crop_info.get("season"),
                "yield": f"{crop_info.get('yield_per_hectare_quintal')} quintal/hectare"
            })
    
    return {
        "status": "success",
        "state": state.title(),
        "matching_crops": matching_crops,
        "count": len(matching_crops)
    }

def get_crop_comparison(crop1: str, crop2: str):
    """Compare two crops side by side."""
    crops_data = load_crops_data()
    crop1_data = crops_data.get("crops", {}).get(crop1.lower())
    crop2_data = crops_data.get("crops", {}).get(crop2.lower())
    
    if not crop1_data or not crop2_data:
        return {
            "status": "error",
            "message": "One or both crops not found"
        }
    
    return {
        "status": "success",
        "comparison": {
            crop1.title(): crop1_data,
            crop2.title(): crop2_data
        }
    }
