# backend/features/location_info.py

import json
import os
import requests
from typing import Dict, List, Optional

# A comprehensive database mapping districts to their Agro-Climatic Zones with recommended crops
AGRO_CLIMATIC_ZONES = {
    "rajasthan": {
        "udaipur": {
            "name": "Sub-Humid Southern Plains and Aravalli Hills (Zone IVa)",
            "crops": ["Maize", "Soybean", "Gram", "Wheat", "Mustard", "Cotton"]
        },
        "chittorgarh": {
            "name": "Sub-Humid Southern Plains and Aravalli Hills (Zone IVa)",
            "crops": ["Maize", "Soybean", "Gram", "Wheat", "Mustard"]
        },
        "jodhpur": {
            "name": "Transitional Plain of Luni Basin (Zone IIa)",
            "crops": ["Bajra (Pearl Millet)", "Moong", "Guar", "Wheat", "Mustard"]
        },
        "jaisalmer": {
            "name": "Arid Western Plains (Zone Ia)",
            "crops": ["Bajra (Pearl Millet)", "Moth Bean", "Guar", "Mustard"]
        },
    },
    "maharashtra": {
        "nashik": {
            "name": "Western Plateau and Hills (Zone VIa)",
            "crops": ["Sugarcane", "Jowar", "Cotton", "Onion", "Groundnut"]
        },
        "pune": {
            "name": "Deccan Plateau (Zone VIa)",
            "crops": ["Sugarcane", "Jowar", "Cotton", "Onion", "Groundnut"]
        },
        "nagpur": {
            "name": "Eastern Plateau and Hills (Zone VIIa)",
            "crops": ["Cotton", "Soybean", "Orange", "Sugarcane", "Rice"]
        },
    },
    "punjab": {
        "ludhiana": {
            "name": "Indo-Gangetic Plains (Zone 1a)",
            "crops": ["Wheat", "Rice", "Cotton", "Maize", "Sugarcane"]
        },
        "amritsar": {
            "name": "Indo-Gangetic Plains (Zone 1a)",
            "crops": ["Wheat", "Rice", "Cotton", "Pulses", "Vegetables"]
        },
    },
    "uttar_pradesh": {
        "lucknow": {
            "name": "Indo-Gangetic Plains (Zone 1a)",
            "crops": ["Wheat", "Rice", "Sugarcane", "Potato", "Vegetables"]
        },
        "kanpur": {
            "name": "Indo-Gangetic Plains (Zone 1a)",
            "crops": ["Wheat", "Rice", "Cotton", "Sugarcane", "Maize"]
        },
    },
    "karnataka": {
        "bangalore": {
            "name": "Eastern Plateau and Hills (Zone VIIa)",
            "crops": ["Coffee", "Sugarcane", "Ragi (Finger Millet)", "Groundnut", "Cotton"]
        },
        "mysore": {
            "name": "Eastern Plateau and Hills (Zone VIIa)",
            "crops": ["Coffee", "Sugarcane", "Cocoa", "Areca nut", "Spices"]
        },
    }
}

def get_agro_climatic_zone_info(city: str, state: str) -> Optional[Dict]:
    """
    Looks up agro-climatic zone and crop recommendations for a given city/district.
    Supports multiple states dynamically.
    """
    state_key = state.lower().replace(" ", "_")
    city_key = city.lower().replace(" ", "_")
    
    if state_key in AGRO_CLIMATIC_ZONES:
        if city_key in AGRO_CLIMATIC_ZONES[state_key]:
            return AGRO_CLIMATIC_ZONES[state_key][city_key]
    
    # Fallback: try to fetch from government agricultural APIs
    return fetch_dynamic_crop_recommendations(city, state)

def fetch_dynamic_crop_recommendations(city: str, state: str) -> Optional[Dict]:
    """
    Dynamically fetches crop recommendations from government agricultural APIs.
    Tries multiple sources if available.
    """
    try:
        # Try to fetch from data.gov.in agricultural API
        api_url = "https://api.data.gov.in/resource/9ef84268-d588-465a-a308-a864a43d0070"
        params = {
            "api-key": os.getenv("DATA_GOV_API_KEY", ""),
            "format": "json",
            "limit": "50",
            "filters[state]": state.title()
        }
        
        response = requests.get(api_url, params=params, timeout=10)
        if response.status_code == 200:
            data = response.json()
            records = data.get("records", [])
            
            # Extract unique commodities from the records
            commodities = set()
            for record in records:
                commodity = record.get("commodity", "").strip()
                if commodity:
                    commodities.add(commodity)
            
            if commodities:
                return {
                    "name": f"Agricultural Zone - {state}",
                    "crops": sorted(list(commodities))[:8],  # Return top 8 crops
                    "source": "data.gov.in - Live Market Data"
                }
    except Exception as e:
        print(f"Error fetching from API: {e}")
    
    # Default fallback
    return {
        "name": f"Agricultural Zone - {state}",
        "crops": ["Wheat", "Rice", "Cotton", "Sugarcane", "Maize", "Groundnut"],
        "source": "Default Recommendations"
    }

def get_recommended_crops(city: str, state: str):
    """
    Returns a list of recommended crops for a given location.
    """
    zone_info = get_agro_climatic_zone_info(city, state)
    if zone_info and "crops" in zone_info:
        return zone_info["crops"]
    
    # Return a default list if the location is not found
    return ["General crop recommendations not available for this area."]

def get_agro_climatic_zone_name(city: str, state: str):
    """
    Returns just the name of the Agro-Climatic Zone.
    """
    zone_info = get_agro_climatic_zone_info(city, state)
    if zone_info and "name" in zone_info:
        return zone_info["name"]
    
    return f"General {state} Zone"

