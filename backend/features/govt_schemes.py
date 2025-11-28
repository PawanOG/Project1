# backend/features/govt_schemes.py

import json
import requests
import os
from typing import Optional

def load_schemes_data(language: str = 'en'):
    """
    Loads the government schemes data from a language-specific JSON file.
    Falls back to local JSON if live API fails.
    """
    filename = f'backend/data/govt_schemes_{language}.json'
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        print(f"Warning: {filename} not found. Falling back to English.")
        try:
            with open('backend/data/govt_schemes_en.json', 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {}

def fetch_live_govt_schemes():
    """
    Fetches government schemes from live APIs and includes hardcoded major schemes.
    Includes well-known government schemes that are always available.
    """
    live_schemes = []
    
    # Add major government schemes that are always available
    major_schemes = [
        {
            "title": "PM Kisan Samman Nidhi Yojana",
            "description": "Direct income support scheme providing financial assistance to all landholding farmers. This is the flagship scheme of the Government of India providing direct cash transfer to farmers' bank accounts.",
            "benefits": "₹6,000 per year (₹2,000 every 4 months) for all eligible farmers",
            "eligibility_criteria": {
                "land_holding": "Any cultivated land",
                "requirement": "Valid Aadhaar and bank account",
                "annual_income": "Below government threshold"
            },
            "url": "https://pmkisan.gov.in",
            "source": "Government of India - PM Kisan Official Portal"
        },
        {
            "title": "Pradhan Mantri Fasal Bima Yojana (PMFBY)",
            "description": "Crop insurance scheme to provide insurance coverage and financial support to farmers in the event of failure of crops due to natural calamities, pests, and diseases.",
            "benefits": "Insurance coverage up to crop value, premium subsidy (48-50% for Kharif, 38-42% for Rabi)",
            "eligibility_criteria": {
                "requirement": "All farmers - tenant, landless, and sharecroppers",
                "crops": "All food crops and commercial crops"
            },
            "url": "https://pmfby.gov.in",
            "source": "Government of India - PMFBY Portal"
        },
        {
            "title": "Soil Health Card Scheme",
            "description": "Soil Health Cards provide information on soil nutrient status, helping farmers apply right quantity of nutrients for better crop productivity and health of soil.",
            "benefits": "Free soil testing and nutrient recommendations, improved crop yield, cost savings on fertilizers",
            "eligibility_criteria": {
                "requirement": "All farmers in all states",
                "benefit": "Free soil testing"
            },
            "url": "https://soilhealth.dac.gov.in",
            "source": "Department of Agriculture & Cooperation"
        },
        {
            "title": "Paramparagat Krishi Vikas Yojana (PKVY)",
            "description": "Organic farming promotion scheme to increase productivity and income of farmers through organic farming practices.",
            "benefits": "Financial assistance of ₹20,000 per hectare, technical training, organic certification support",
            "eligibility_criteria": {
                "farming_type": "Willing to practice organic farming",
                "area": "Minimum 1 hectare or group of farmers"
            },
            "url": "https://www.dac.gov.in",
            "source": "Ministry of Agriculture & Farmers Welfare"
        },
        {
            "title": "Pradhan Mantri Kisan Maandhan Yojana (PKMMY)",
            "description": "Pension scheme for small and marginal farmers providing social security and financial stability post-retirement.",
            "benefits": "Monthly pension of ₹3,000 after attaining the age of 60 years",
            "eligibility_criteria": {
                "land_holding": "Marginal and small farmers",
                "age": "Between 18-40 years at enrollment"
            },
            "url": "https://maandhan.in",
            "source": "Government of India - Pension Portal"
        }
    ]
    
    live_schemes.extend(major_schemes)
    
    # Try to fetch from data.gov.in Agriculture Schemes API (optional enhancement)
    try:
        api_url = "https://api.data.gov.in/resource/e4346550-2dcb-4d02-b8ac-a14288291667"
        params = {
            "api-key": os.getenv("DATA_GOV_API_KEY", ""),
            "format": "json",
            "limit": "50"
        }
        
        response = requests.get(api_url, params=params, timeout=10)
        if response.status_code == 200:
            data = response.json()
            records = data.get("records", [])
            
            for record in records:
                scheme = {
                    "title": record.get("scheme_name", ""),
                    "description": record.get("scheme_description", ""),
                    "benefits": record.get("benefits", ""),
                    "eligibility_criteria": {
                        "ministry": record.get("ministry", ""),
                        "year_launched": record.get("year_launched", "")
                    },
                    "url": record.get("scheme_link", ""),
                    "source": "data.gov.in - Government of India"
                }
                if scheme["title"]:
                    live_schemes.append(scheme)
    except Exception as e:
        print(f"Optional: Error fetching from data.gov.in: {e}")
    
    return live_schemes

def check_eligibility(scheme: dict, farmer_profile: dict) -> bool:
    """
    Checks if a farmer is eligible for a given scheme based on their profile.
    """
    criteria = scheme.get("eligibility_criteria", {})
    
    # Check gender criteria if specified
    if "gender" in criteria and farmer_profile.get("gender"):
        if criteria["gender"].lower() != farmer_profile["gender"].lower():
            return False
            
    # Check land holding criteria
    if "min_land_holding_acres" in criteria and farmer_profile.get("land_holding_acres"):
        if farmer_profile["land_holding_acres"] < criteria["min_land_holding_acres"]:
            return False
            
    # Check if the farmer is a loanee
    if "is_loanee" in criteria and farmer_profile.get("is_loanee") is not None:
        if criteria["is_loanee"] != farmer_profile["is_loanee"]:
            return False
            
    # If all checks pass, the farmer is eligible
    return True

def get_schemes_for_farmer(state: str, farmer_profile: dict, language: str = 'en'):
    """
    Retrieves a personalized list of government schemes a farmer is eligible for.
    First tries to fetch live data, then falls back to local JSON.
    """
    # Try to get live schemes first
    live_schemes = fetch_live_govt_schemes()
    
    # Load local schemes as fallback/supplement
    local_data = load_schemes_data(language)
    national_schemes = local_data.get("national_schemes", [])
    state_schemes = local_data.get("state_specific_schemes", {}).get(state.title(), [])
    
    # Combine live and local schemes (live first for priority)
    all_available_schemes = live_schemes + national_schemes + state_schemes
    
    # Filter the schemes based on the farmer's profile
    eligible_schemes = [
        scheme for scheme in all_available_schemes 
        if check_eligibility(scheme, farmer_profile)
    ]
    
    # If no eligible schemes found with filters, return all schemes (less filtering)
    if not eligible_schemes:
        eligible_schemes = all_available_schemes[:10]  # Return top 10 schemes
    
    return {
        "query": {
            "state": state,
            "language": language,
            "farmer_profile": farmer_profile,
            "total_schemes": len(all_available_schemes)
        },
        "eligible_schemes": eligible_schemes,
        "message": f"Found {len(eligible_schemes)} schemes for farmers in {state}"
    }
