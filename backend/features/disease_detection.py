# backend/features/disease_detection.py
from fastapi import UploadFile
import cv2
import numpy as np
from io import BytesIO
import os
import json
from typing import Dict, List, Optional

# Extended comprehensive crop disease database with more crops and diseases
DISEASE_DATABASE = {
    "tomato": {
        "late_blight": {
            "name": "Tomato Late Blight",
            "description": "Fungal disease causing water-soaked spots on leaves and fruit",
            "severity_levels": {"mild": "10-25% of leaves affected", "moderate": "25-50% affected", "severe": "50%+ affected"},
            "symptoms": ["Brown spots with concentric rings", "White mold on leaf undersides", "Fruit rot", "Rapid spread in wet conditions"],
            "organic_remedies": [
                "Remove and destroy infected plant parts immediately",
                "Ensure good air circulation by spacing plants properly",
                "Apply copper sulfate solution (Bordeaux mixture)",
                "Use neem oil spray every 7-10 days",
                "Mulch soil to prevent spore splash",
                "Avoid overhead watering - use drip irrigation"
            ],
            "chemical_solutions": [
                "Apply mancozeb (75% WP) at 2g per liter of water",
                "Use chlorothalonil (75% WP) every 10 days",
                "Apply metalaxyl (Ridomil) for severe infections",
                "Follow label instructions and spray every 7-14 days"
            ],
            "prevention": "Use resistant varieties, maintain plant hygiene, ensure proper drainage",
            "duration": "7-14 days with treatment",
            "cost_estimate": "₹200-500 for treatment"
        },
        "early_blight": {
            "name": "Tomato Early Blight",
            "description": "Fungal disease starting on lower leaves and moving upward",
            "severity_levels": {"mild": "Lower leaves only", "moderate": "Mid-section affected", "severe": "Entire plant affected"},
            "symptoms": ["Dark brown spots with target-like rings", "Yellowing around spots", "Leaf wilting", "Leaf drop"],
            "organic_remedies": [
                "Remove lower leaves (up to 12 inches from soil)",
                "Apply sulfur dust or wettable sulfur spray",
                "Use Bacillus subtilis biofungicide",
                "Increase air circulation by pruning lower branches",
                "Mulch to prevent soil splash",
                "Remove fallen leaves from ground"
            ],
            "chemical_solutions": [
                "Spray mancozeb starting when disease appears",
                "Use chlorothalonil (Bravo) bi-weekly",
                "Apply azoxystrobin (Abound) for resistance",
                "Rotate fungicides to prevent resistance"
            ],
            "prevention": "Space plants properly, water at soil level, remove infected leaves",
            "duration": "10-21 days with treatment",
            "cost_estimate": "₹150-400 for treatment"
        },
        "powdery_mildew": {
            "name": "Tomato Powdery Mildew",
            "description": "White fungal coating on leaves reducing photosynthesis",
            "severity_levels": {"mild": "<20% coverage", "moderate": "20-50% coverage", "severe": ">50% coverage"},
            "symptoms": ["White powder on leaves", "Distorted leaves", "Reduced fruit quality", "Leaf curling"],
            "organic_remedies": [
                "Spray baking soda solution (1 tbsp per gallon water with soap)",
                "Apply sulfur dust or spray",
                "Use potassium bicarbonate fungicide",
                "Spray neem oil solution (5% concentration)",
                "Ensure adequate air circulation",
                "Remove heavily infected leaves"
            ],
            "chemical_solutions": [
                "Apply sulfur-based fungicides",
                "Use triazole fungicides (Folicur, Tilt)",
                "Spray quinoxafen for severe cases",
                "Apply fungicides every 7-10 days"
            ],
            "prevention": "Improve air circulation, avoid overhead watering, remove infected leaves",
            "duration": "5-10 days with treatment",
            "cost_estimate": "₹100-300 for treatment"
        },
        "septoria_leaf_spot": {
            "name": "Tomato Septoria Leaf Spot",
            "description": "Circular spots with dark borders and gray centers",
            "severity_levels": {"mild": "Few spots on lower leaves", "moderate": "Multiple leaves affected", "severe": "Widespread defoliation"},
            "symptoms": ["Circular spots with concentric rings", "Tiny black specks in center", "Premature leaf drop", "Dark spots on stems"],
            "organic_remedies": [
                "Remove infected leaves promptly",
                "Apply copper fungicide spray",
                "Improve air circulation",
                "Mulch to prevent soil splash",
                "Use disease-free seeds"
            ],
            "chemical_solutions": [
                "Apply mancozeb or chlorothalonil",
                "Use azoxystrobin for prevention",
                "Spray every 7-10 days"
            ],
            "prevention": "Use resistant varieties, crop rotation, proper spacing",
            "duration": "7-14 days with treatment",
            "cost_estimate": "₹150-350 for treatment"
        }
    },
    "rice": {
        "blast": {
            "name": "Rice Blast Disease",
            "description": "Fungal disease affecting leaves, stems, and grain",
            "severity_levels": {"mild": "Leaf spots only", "moderate": "Stem involvement", "severe": "Panicle blast - crop failure risk"},
            "symptoms": ["Diamond-shaped lesions on leaves", "Gray spots with brown margins", "Neck blast on panicles", "White grain (unfilled)"],
            "organic_remedies": [
                "Use blast-resistant rice varieties",
                "Apply Bacillus species biocontrol agents",
                "Maintain proper water management",
                "Avoid excessive nitrogen fertilizer",
                "Remove infected plant residues",
                "Ensure proper spacing for air flow"
            ],
            "chemical_solutions": [
                "Spray azoxystrobin (Quadris) - 1 ml per liter",
                "Use tricyclazole (Beam) at 0.6g per liter",
                "Apply propiconazole fungicide",
                "Spray at tillering and heading stages"
            ],
            "prevention": "Use resistant varieties, proper spacing, avoid flooding, balanced fertilization",
            "duration": "10-21 days with treatment",
            "cost_estimate": "₹300-600 for treatment"
        },
        "brown_spot": {
            "name": "Rice Brown Spot",
            "description": "Fungal disease causing brown spots on leaves",
            "severity_levels": {"mild": "Few spots", "moderate": "Multiple lesions", "severe": "Extensive damage"},
            "symptoms": ["Small brown spots with darker margins", "Circular lesions", "Early grain discoloration", "Premature ripening"],
            "organic_remedies": [
                "Use disease-resistant varieties",
                "Apply zinc and phosphorus fertilizers",
                "Use Pseudomonas fluorescens bioagent",
                "Maintain proper water levels",
                "Remove infected crop residues"
            ],
            "chemical_solutions": [
                "Spray mancozeb (2.5g per liter)",
                "Use carbendazim (0.5g per liter)",
                "Apply azoxystrobin fungicide",
                "Spray at active tillering and boot stages"
            ],
            "prevention": "Balanced fertilizer use, proper water management, seed treatment",
            "duration": "7-14 days with treatment",
            "cost_estimate": "₹200-450 for treatment"
        },
        "leaf_scald": {
            "name": "Rice Leaf Scald",
            "description": "Bacterial disease causing white lesions on leaves",
            "severity_levels": {"mild": "Few lesions", "moderate": "Multiple leaves affected", "severe": "Severe defoliation"},
            "symptoms": ["Narrow white lesions with brown margins", "Lesions start from leaf tips", "Necrotic areas", "Leaf shredding"],
            "organic_remedies": [
                "Remove infected leaves",
                "Improve drainage",
                "Apply copper bactericide",
                "Use disease-free seeds"
            ],
            "chemical_solutions": [
                "Apply copper sulfate",
                "Use streptomycin sulfate",
                "Apply bacteriocides as per label"
            ],
            "prevention": "Use resistant varieties, proper spacing, sanitation",
            "duration": "10-20 days with treatment",
            "cost_estimate": "₹250-500 for treatment"
        }
    },
    "wheat": {
        "rust": {
            "name": "Wheat Rust (Leaf/Stem Rust)",
            "description": "Fungal disease causing rust-colored pustules on leaves",
            "severity_levels": {"mild": "<10% infection", "moderate": "10-25% infection", "severe": ">25% infection"},
            "symptoms": ["Reddish-orange pustules on leaves", "Stem discoloration", "Reduced grain fill", "Premature senescence"],
            "organic_remedies": [
                "Use rust-resistant wheat varieties",
                "Apply sulfur dust when rust appears",
                "Use Bacillus species biocontrol",
                "Maintain plant spacing for air circulation",
                "Remove infected plant debris"
            ],
            "chemical_solutions": [
                "Spray propiconazole (1 ml per liter) at flag leaf stage",
                "Use azoxystrobin (Quadris)",
                "Apply triazole fungicides every 10-14 days",
                "Use combination fungicides for broader protection"
            ],
            "prevention": "Grow resistant varieties, remove volunteers, proper spacing",
            "duration": "7-14 days with treatment",
            "cost_estimate": "₹250-500 for treatment"
        },
        "powdery_mildew": {
            "name": "Wheat Powdery Mildew",
            "description": "White fungal coating on leaves",
            "severity_levels": {"mild": "Lower leaves only", "moderate": "Mid-section affected", "severe": "Flag leaf severely affected"},
            "symptoms": ["White powdery coating", "Stunted growth", "Reduced grain quality", "Leaf yellowing"],
            "organic_remedies": [
                "Apply sulfur dust or spray",
                "Use neem oil solution",
                "Spray baking soda solution",
                "Ensure good air circulation",
                "Use sulfur-based biocontrol agents"
            ],
            "chemical_solutions": [
                "Spray sulfur-based fungicides",
                "Use triazole fungicides at boot stage",
                "Apply quinoxafen for prevention",
                "Spray 2-3 times during season"
            ],
            "prevention": "Proper spacing, avoid excessive nitrogen, select resistant varieties",
            "duration": "5-10 days with treatment",
            "cost_estimate": "₹150-350 for treatment"
        }
    },
    "cotton": {
        "leaf_spot": {
            "name": "Cotton Leaf Spot",
            "description": "Fungal leaf disease causing spots and defoliation",
            "severity_levels": {"mild": "Lower leaves affected", "moderate": "Multiple canopies affected", "severe": "Extensive defoliation"},
            "symptoms": ["Brown to gray spots on leaves", "Concentric rings", "Leaf yellowing and drop", "Premature defoliation"],
            "organic_remedies": [
                "Remove infected leaves and plant parts",
                "Apply copper-based fungicide",
                "Use neem oil spray",
                "Increase plant spacing",
                "Remove crop residues after harvest"
            ],
            "chemical_solutions": [
                "Spray mancozeb (2g per liter)",
                "Use chlorothalonil fungicide",
                "Apply azoxystrobin for prevention",
                "Spray every 10-15 days as needed"
            ],
            "prevention": "Use resistant varieties, proper spacing, clean seeds",
            "duration": "10-20 days with treatment",
            "cost_estimate": "₹200-450 for treatment"
        },
        "verticillium_wilt": {
            "name": "Cotton Verticillium Wilt",
            "description": "Soil-borne fungal disease causing wilting",
            "severity_levels": {"mild": "Partial wilting during day", "moderate": "Consistent wilting", "severe": "Plant death"},
            "symptoms": ["One-sided leaf yellowing", "Wilting despite soil moisture", "Brown vascular discoloration", "Plant death"],
            "organic_remedies": [
                "Use wilt-resistant cotton varieties",
                "Practice crop rotation (3-4 years)",
                "Apply beneficial soil fungi (Trichoderma)",
                "Improve soil drainage",
                "Use organic matter to boost soil health"
            ],
            "chemical_solutions": [
                "Soil treatment with carbendazim before planting",
                "Drench with benomyl solution",
                "Use systemic fungicides if available",
                "Chemical treatments are often ineffective - prevention is key"
            ],
            "prevention": "Crop rotation, resistant varieties, soil sterilization",
            "duration": "Prevention only - no cure once infected",
            "cost_estimate": "₹500-1000 prevention cost"
        },
        "anthracnose": {
            "name": "Cotton Anthracnose",
            "description": "Fungal disease causing circular lesions on leaves and bolls",
            "severity_levels": {"mild": "Few lesions", "moderate": "Multiple lesions on leaves", "severe": "Boll rot"},
            "symptoms": ["Circular lesions with reddish margins", "Dark spots on bolls", "Boll rot", "Seed damage"],
            "organic_remedies": [
                "Remove infected plant parts",
                "Apply copper fungicide",
                "Use disease-free seeds",
                "Improve air circulation"
            ],
            "chemical_solutions": [
                "Apply mancozeb or benomyl",
                "Use azoxystrobin",
                "Spray every 10-14 days"
            ],
            "prevention": "Use treated seeds, resistant varieties, crop rotation",
            "duration": "10-14 days with treatment",
            "cost_estimate": "₹200-400 for treatment"
        }
    }
}

def get_available_crops() -> List[str]:
    """Return list of available crops in the database"""
    return list(DISEASE_DATABASE.keys())

def get_diseases_for_crop(crop_name: str) -> List[str]:
    """Return list of diseases for a specific crop"""
    crop_lower = crop_name.lower()
    if crop_lower in DISEASE_DATABASE:
        return list(DISEASE_DATABASE[crop_lower].keys())
    return []

def get_disease_count_by_crop() -> Dict[str, int]:
    """Return count of diseases per crop"""
    return {crop: len(diseases) for crop, diseases in DISEASE_DATABASE.items()}


def analyze_image_for_disease(image_data: bytes, crop_type: str = "tomato"):
    """
    Analyzes a crop image to detect diseases using image processing techniques.
    Uses color analysis and feature detection as a preliminary ML approach.
    """
    try:
        # Convert bytes to numpy array
        nparr = np.frombuffer(image_data, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is None:
            return {
                "error": "Could not process image. Please upload a valid image file.",
                "status": "failure"
            }
        
        # Image preprocessing
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
        img_hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
        
        # Analyze color distribution for disease indicators
        disease_indicators = analyze_color_patterns(img_hsv, crop_type)
        
        if disease_indicators["detected"]:
            disease_name = disease_indicators["disease"]
            if crop_type.lower() in DISEASE_DATABASE and disease_name.lower() in DISEASE_DATABASE[crop_type.lower()]:
                disease_info = DISEASE_DATABASE[crop_type.lower()][disease_name.lower()]
                
                return {
                    "status": "success",
                    "crop_type": crop_type,
                    "detected_disease": disease_info["name"],
                    "confidence_score": disease_indicators["confidence"],
                    "description": disease_info["description"],
                    "symptoms": disease_info["symptoms"],
                    "organic_remedies": disease_info["organic_remedies"],
                    "chemical_solutions": disease_info["chemical_solutions"],
                    "prevention": disease_info["prevention"]
                }
        
        return {
            "status": "success",
            "crop_type": crop_type,
            "detected_disease": "Healthy Plant",
            "confidence_score": 0.95,
            "description": "The plant appears to be healthy based on the image analysis.",
            "symptoms": ["No visible disease symptoms detected"],
            "organic_remedies": ["Maintain proper irrigation", "Ensure adequate spacing", "Practice regular monitoring"],
            "chemical_solutions": ["No treatment needed"],
            "prevention": "Continue with regular crop management practices"
        }
    
    except Exception as e:
        return {
            "error": f"Image analysis failed: {str(e)}",
            "status": "failure"
        }

def analyze_color_patterns(img_hsv, crop_type: str):
    """
    Analyzes HSV color patterns in the image to detect disease indicators.
    Brown, gray, white, or reddish spots may indicate disease.
    """
    # Define color ranges for disease indicators
    # Brown spots (late blight, early blight, leaf spot)
    lower_brown = np.array([10, 50, 50])
    upper_brown = np.array([25, 255, 200])
    
    # White/gray spots (powdery mildew)
    lower_white = np.array([0, 0, 150])
    upper_white = np.array([180, 50, 255])
    
    # Red/orange spots (rust)
    lower_red = np.array([0, 100, 100])
    upper_red = np.array([15, 255, 255])
    
    brown_mask = cv2.inRange(img_hsv, lower_brown, upper_brown)
    white_mask = cv2.inRange(img_hsv, lower_white, upper_white)
    red_mask = cv2.inRange(img_hsv, lower_red, upper_red)
    
    brown_ratio = cv2.countNonZero(brown_mask) / (img_hsv.size / 3)
    white_ratio = cv2.countNonZero(white_mask) / (img_hsv.size / 3)
    red_ratio = cv2.countNonZero(red_mask) / (img_hsv.size / 3)
    
    # Determine disease based on color ratios
    if brown_ratio > 0.15 and crop_type.lower() == "tomato":
        return {"detected": True, "disease": "late_blight", "confidence": 0.75 + (brown_ratio * 0.2)}
    elif brown_ratio > 0.10 and crop_type.lower() in ["rice", "wheat", "cotton"]:
        return {"detected": True, "disease": "leaf_spot" if crop_type.lower() == "cotton" else "brown_spot", "confidence": 0.70 + (brown_ratio * 0.2)}
    elif white_ratio > 0.20:
        return {"detected": True, "disease": "powdery_mildew", "confidence": 0.80 + (white_ratio * 0.15)}
    elif red_ratio > 0.10:
        return {"detected": True, "disease": "rust", "confidence": 0.75 + (red_ratio * 0.15)}
    
    return {"detected": False, "disease": None, "confidence": 0.0}

def simulate_disease_detection(image: UploadFile):
    """
    Main function to process uploaded image and detect diseases.
    This function is called from the FastAPI endpoint with UploadFile.
    """
    try:
        # Read image file synchronously (this is fine since we're not in async context)
        image_data = image.file.read()
        
        # Extract crop type from image filename if possible
        crop_type = "tomato"  # Default
        if image.filename:
            filename_lower = image.filename.lower()
            if any(word in filename_lower for word in ["rice"]):
                crop_type = "rice"
            elif any(word in filename_lower for word in ["wheat"]):
                crop_type = "wheat"
            elif any(word in filename_lower for word in ["cotton"]):
                crop_type = "cotton"
        
        # Analyze the image
        result = analyze_image_for_disease(image_data, crop_type)
        return result
    
    except Exception as e:
        return {
            "error": f"Failed to process image: {str(e)}",
            "status": "failure"
        }
