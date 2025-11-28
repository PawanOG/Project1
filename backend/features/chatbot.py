# backend/features/chatbot.py

import json
import requests
from backend import config

def load_knowledge_base():
    """Loads the agricultural rules from our JSON file to give the AI context."""
    try:
        with open('backend/data/agri_knowledge.json', 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

async def generate_chatbot_response(user_message: str, history: list = [], language: str = 'en'):
    """
    Generates a conversational response from the AI chatbot with demo responses.
    """
    # Demo responses for testing without API
    demo_responses_en = {
        "default": "🌾 Hello! I'm KrishiMitra, your AI farming assistant. I can help you with crop disease identification, pest management, fertilizer recommendations, irrigation schedules, and government schemes for farmers. What would you like to know about your farm today?",
        "disease": "🦠 For crop diseases, I recommend:\n• Check leaf symptoms carefully\n• Identify the color and pattern of spots\n• Use neem oil spray (10ml per liter) for organic control\n• For severe cases, use fungicides like Mancozeb\n• Always read product labels before use",
        "fertilizer": "🌱 For optimal crop nutrition:\n• Use balanced NPK (19-19-19) during vegetative stage\n• Switch to higher phosphorus (like 12-52-10) during flowering\n• Apply micronutrients (Zinc, Iron) if yellowing appears\n• Best time: early morning or late evening\n• Water thoroughly after application",
        "irrigation": "💧 For proper irrigation:\n• Most crops need 20-30mm per week\n• Check soil moisture before watering\n• Drip irrigation saves 40-50% water\n• Avoid water logging\n• Season and crop type matter - adjust accordingly",
        "scheme": "📜 Government schemes available:\n• PM Kisan: ₹6000/year direct benefit\n• Pradhan Mantri Fasal Bima Yojana: Crop insurance\n• Agricultural loans with subsidized interest\n• Soil health card program\n• Visit your local agricultural office for more details"
    }
    
    demo_responses_hi = {
        "default": "🌾 नमस्ते! मैं कृषि मित्र हूँ, आपका AI खेती सहायक। मैं फसल रोग पहचान, कीट प्रबंधन, खाद की सिफारिशें, सिंचाई और सरकारी योजनाओं में आपकी मदद कर सकता हूँ। आप आज अपने खेत के बारे में क्या जानना चाहते हैं?",
        "disease": "🦠 फसल रोगों के लिए सुझाव:\n• पत्तियों के लक्षणों को ध्यान से देखें\n• धब्बों का रंग और पैटर्न पहचानें\n• जैविक नियंत्रण के लिए नीम का तेल (1 लीटर में 10ml) स्प्रे करें\n• गंभीर मामलों में मैंकोजेब जैसे कवकनाशी का उपयोग करें\n• उपयोग से पहले हमेशा लेबल पढ़ें",
        "fertilizer": "🌱 फसल पोषण के लिए:\n• बढ़वार अवस्था में संतुलित NPK (19-19-19) का उपयोग करें\n• फूल आने पर उच्च फॉस्फोरस (12-52-10) में बदलें\n• पीलापन दिखे तो सूक्ष्म पोषक तत्व (जिंक, लोहा) लागू करें\n• सर्वोत्तम समय: सुबह जल्दी या शाम को\n• आवेदन के बाद अच्छी तरह पानी दें",
        "irrigation": "💧 सही सिंचाई के लिए:\n• अधिकांश फसलों को प्रति सप्ताह 20-30mm पानी चाहिए\n• पानी देने से पहले मिट्टी की नमी जांचें\n• ड्रिप सिंचाई 40-50% पानी बचाती है\n• जलभराव से बचें\n• मौसम और फसल के अनुसार समायोजित करें",
        "scheme": "📜 उपलब्ध सरकारी योजनाएं:\n• PM किसान: ₹6000/वर्ष सीधा लाभ\n• प्रधान मंत्री फसल बीमा योजना: फसल बीमा\n• कृषि ऋण सब्सिडी वाली ब्याज दर पर\n• मिट्टी स्वास्थ्य कार्ड कार्यक्रम\n• अधिक जानकारी के लिए अपने स्थानीय कृषि कार्यालय जाएँ"
    }
    
    # Select language
    demo_responses = demo_responses_hi if language == 'hi' else demo_responses_en
    
    # Determine which demo response to give based on keywords
    user_msg_lower = user_message.lower()
    if any(word in user_msg_lower for word in ['disease', 'pest', 'spot', 'रोग', 'कीट', 'धब्बा']):
        ai_response = demo_responses.get('disease', demo_responses['default'])
    elif any(word in user_msg_lower for word in ['fertilizer', 'fertiliser', 'nutrient', 'khad', 'खाद', 'पोषक']):
        ai_response = demo_responses.get('fertilizer', demo_responses['default'])
    elif any(word in user_msg_lower for word in ['irrigation', 'water', 'pani', 'सिंचाई', 'पानी']):
        ai_response = demo_responses.get('irrigation', demo_responses['default'])
    elif any(word in user_msg_lower for word in ['scheme', 'loan', 'subsidy', 'yojana', 'योजना', 'कर्ज']):
        ai_response = demo_responses.get('scheme', demo_responses['default'])
    else:
        ai_response = demo_responses['default']
    
    return {"response": ai_response.strip()}
