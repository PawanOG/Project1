# backend/features/productivity_booster.py

import json
import requests
from backend import config

async def generate_expert_advice(crop: str, crop_stage: str, problem_description: str, goal: str, lang: str = 'en'):
    """
    Generates an expert, multi-part advisory plan using an advanced AI prompt.
    """
    # Demo responses for testing without API
    demo_responses = {
        'en': f"""
🌾 **EXPERT DIAGNOSIS & PRODUCTIVITY PLAN FOR {crop.upper()}**

**1. 🔍 Disease/Problem Diagnosis:**
Based on your description: "{problem_description}" at {crop_stage} stage
- Most likely condition: Fungal infection or nutrient deficiency
- Confidence level: Likely
- Recommended observation: Check leaf undersides for spots or discoloration

**2. 🌿 Organic Solutions:**
- **Neem Oil Spray**: Mix 10ml neem oil per liter of water. Spray on affected leaves in the evening.
- **Sulfur Powder**: Apply 2-3kg per acre, diluted in water. Effective against fungal issues.
- **Cow Dung Solution**: Ferment cow dung for 5 days, spray as a natural strengthening agent.

**3. ⚗️ Chemical Solutions:**
- **Mancozeb**: 2.5g per liter of water. Use for fungal control.
- **Imidacloprid**: 3ml per 10 liters water. Effective against pests.
⚠️ **SAFETY WARNING**: Always read product labels carefully. Use recommended dosage. Wear protective equipment.

**4. 📈 Productivity Boosters for {goal}:**
- At {crop_stage} stage, apply balanced NPK fertilizer (19-19-19) as foliar spray.
- Ensure proper irrigation: 25-30mm water per week.
- Mulch around plants to retain moisture and regulate temperature.

Good luck with your {crop} farming! 🎉
        """,
        'hi': f"""
🌾 **{crop.upper()} के लिए विशेषज्ञ निदान और उत्पादकता योजना**

**1. 🔍 रोग/समस्या निदान:**
आपके विवरण के आधार पर: "{problem_description}" {crop_stage} चरण में
- संभावित समस्या: कवक संक्रमण या पोषक तत्वों की कमी
- आत्मविश्वास स्तर: संभावित
- अवलोकन: पत्तियों के निचले हिस्से में धब्बों की जांच करें

**2. 🌿 जैविक समाधान:**
- **नीम तेल स्प्रे**: 10ml नीम तेल को 1 लीटर पानी में मिलाएं। शाम को प्रभावित पत्तियों पर स्प्रे करें।
- **सल्फर पाउडर**: 2-3kg प्रति एकड़ पानी में मिलाकर लगाएं।
- **गोमूत्र घोल**: 5 दिन के लिए किण्वित करें, प्राकृतिक शक्तिकारक के रूप में स्प्रे करें।

**3. ⚗️ रासायनिक समाधान:**
- **मैंकोजेब**: 1 लीटर पानी में 2.5 ग्राम। कवक नियंत्रण के लिए।
- **इमिडाक्लोप्रिड**: 10 लीटर पानी में 3ml। कीटों के लिए प्रभावी।
⚠️ **सुरक्षा चेतावनी**: हमेशा उत्पाद लेबल पढ़ें। सुरक्षात्मक उपकरण पहनें।

**4. 📈 {goal} के लिए उत्पादकता बूस्टर:**
- {crop_stage} चरण में संतुलित NPK खाद (19-19-19) स्प्रे करें।
- उचित सिंचाई सुनिश्चित करें: प्रति सप्ताह 25-30mm पानी।
- पौधों के चारों ओर गीली घास लगाएं नमी बनाए रखने के लिए।

आपकी {crop} खेती के लिए शुभकामनाएं! 🎉
        """
    }
    
    ai_plan = demo_responses.get(lang, demo_responses['en'])
    
    return {"expert_plan": ai_plan.strip()}
