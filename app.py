# app.py - The Streamlit User Interface for KrishiMitra

import streamlit as st
import requests
import pandas as pd
from io import BytesIO

# --- Page Configuration ---
st.set_page_config(
    page_title="KrishiMitra - AI Farming Assistant",
    page_icon="🌾",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- UI CSS: white background + high-contrast text, buttons, and tables ---
st.markdown(
    """
    <style>
    /* Base: white background, dark text for high contrast */
    html, body, .main, .block-container, .stApp {
        background-color: #ffffff !important;
        color: #111827 !important; /* near-black for readability */
    }

    /* Headings and important labels: green accent (agriculture theme) */
    h1, h2, h3, h4, h5, h6, .stHeader {
        color: #0b6623 !important;
    }

    /* Links and inline anchors */
    a, .stMarkdown a {
        color: #0d6efd !important;
    }

    /* Sidebar: keep white and readable */
    .css-1lcbmhc.e1fqkh3o2, .sidebar .sidebar-content, .css-1oe6wy4 {
        background-color: #ffffff !important;
        color: #111827 !important;
    }

    /* Buttons: green primary with white text for good contrast */
    .stButton>button, button {
        background-color: #0b6623 !important;
        color: #ffffff !important;
        border: none !important;
        box-shadow: none !important;
    }
    .stButton>button:hover, button:hover {
        background-color: #084d16 !important;
    }

    /* Metrics, labels and text inputs */
    .stMetric, .stMetricDelta, label, .css-1d391kg {
        color: #111827 !important;
    }
    input, textarea, select, .stTextInput>div>input {
        color: #111827 !important;
        background-color: #ffffff !important;
        border: 1px solid #e6e6e6 !important;
    }

    /* Tables / DataFrames: dark text, pale header background for contrast */
    .stDataFrame table thead th, .stTable thead th {
        background-color: #f1f5f9 !important;
        color: #111827 !important;
    }
    .stDataFrame table tbody td, .stTable tbody td {
        background-color: #ffffff !important;
        color: #111827 !important;
    }

    /* Charts and SVG text (axes, labels) */
    .stChart svg text, .stPlotlyChart svg text {
        fill: #111827 !important;
        color: #111827 !important;
    }

    /* Small utility: lighten cards and alerts while keeping text dark */
    .stAlert, .stInfo, .stSuccess, .stWarning, .stError {
        background-color: #ffffff !important;
        color: #111827 !important;
        border-left: 4px solid rgba(11,102,35,0.12) !important;
    }

    /* Fallback for any remaining Streamlit generated classes */
    [class^="css-"] {
        color: #111827 !important;
    }

    /* Metric cards: ensure crop names and labels are black */
    .stMetric, .stMetric label, .stMetric > div {
        color: #111827 !important;
    }
    .stMetric [data-testid="stMetricValue"] {
        color: #111827 !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)
# --- Backend API URL ---
BACKEND_URL = "http://127.0.0.1:8000"

# --- 1. BHASHABUDDY: TRANSLATION DICTIONARY ---
translations = {
    "en": {
        "header": "KrishiMitra",
        "subheader": "Your AI-powered assistant for smart farming decisions in India.",
        "bhashabuddy_header": "BhashaBuddy",
        "choose_language": "Choose Language:",
        "sidebar_info": "Select a language for a fully translated experience.",
        "tab_expert_diagnosis": "👩‍⚕️ Expert Diagnosis",
        "tab_mandi": "📈 Mandi Prices",
        "tab_health": "🌿 Crop Health",
        "tab_schemes": "📜 Govt. Schemes",
        "tab_recommendations": "🌍 Crop Recommendations",
        "expert_header": "🧠 Expert Diagnosis & Productivity Plan",
        "expert_desc": "Describe your crop's situation to get a detailed action plan from our AI agronomist.",
        "enter_crop": "1. Enter Your Crop:",
        "crop_stage": "2. Select Crop Stage:",
        "problem_desc": "3. Describe the Problem (e.g., 'yellow spots on lower leaves'):",
        "goal": "4. What is your primary goal?",
        "get_plan_button": "Generate Expert Plan",
        "ai_spinner": "🤖 KrishiNet AI is analyzing your situation...",
        "expert_plan_header": "Your Custom Action Plan:",
        "listen_plan": "Listen to this Plan",
        "audio_spinner": "Generating audio...",
        "audio_error": "Sorry, could not generate audio.",
        "chatbot_header": "💬 Quick Chat",
        "chat_input_placeholder": "Ask a quick question...",
    },
    "hi": {
        "header": "कृषि मित्र",
        "subheader": "भारत में स्मार्ट खेती के फैसलों के लिए आपका एआई-संचालित सहायक।",
        "bhashabuddy_header": "भाषाबडी",
        "choose_language": "भाषा चुनें:",
        "sidebar_info": "पूरी तरह से अनुवादित अनुभव के लिए एक भाषा चुनें।",
        "tab_expert_diagnosis": "👩‍⚕️ विशेषज्ञ निदान",
        "tab_mandi": "📈 मंडी कीमतें",
        "tab_health": "🌿 फसल स्वास्थ्य",
        "tab_schemes": "📜 सरकारी योजनाएं",
        "tab_recommendations": "🌍 फसल सिफारिशें",
        "expert_header": "🧠 विशेषज्ञ निदान और उत्पादकता योजना",
        "expert_desc": "हमारे एआई कृषि विज्ञानी से विस्तृत कार्य योजना प्राप्त करने के लिए अपनी फसल की स्थिति का वर्णन करें।",
        "enter_crop": "1. अपनी फसल दर्ज करें:",
        "crop_stage": "2. फसल की अवस्था चुनें:",
        "problem_desc": "3. समस्या का वर्णन करें (जैसे, 'निचली पत्तियों पर पीले धब्बे'):",
        "goal": "4. आपका प्राथमिक लक्ष्य क्या है?",
        "get_plan_button": "विशेषज्ञ योजना बनाएं",
        "ai_spinner": "🤖 कृषिनेत्र एआई आपकी स्थिति का विश्लेषण कर रहा है...",
        "expert_plan_header": "आपकी कस्टम कार्य योजना:",
        "listen_plan": "इस योजना को सुनें",
        "audio_spinner": "ऑडियो बना रहा है...",
        "audio_error": "क्षमा करें, ऑडियो नहीं बन सका।",
        "chatbot_header": "💬 त्वरित चैट",
        "chat_input_placeholder": "एक त्वरित प्रश्न पूछें...",
    },
    "mr": {
        "header": "कृषीमित्र",
        "subheader": "भारतातील स्मार्ट शेतीच्या निर्णयांसाठी तुमचा एआय-शक्ती असलेला सहाय्यक.",
        "bhashabuddy_header": "भाषाबडी",
        "choose_language": "भाषा निवडा:",
        "sidebar_info": "पूर्णपणे अनुवादित अनुभवासाठी एक भाषा निवडा.",
        "tab_expert_diagnosis": "👩‍⚕️ विशेषज्ञ निदान",
        "tab_mandi": "📈 मंडी भाव",
        "tab_health": "🌿 पीक आरोग्य",
        "tab_schemes": "📜 सरकारी योजना",
        "tab_recommendations": "🌍 पीक शिफारसी",
        "expert_header": "🧠 विशेषज्ञ निदान आणि उत्पादकता योजना",
        "expert_desc": "आमच्या एआय कृषीशास्त्रज्ञाकडून तपशीलवार कृती योजना मिळवण्यासाठी तुमच्या पिकाची परिस्थिती सांगा.",
        "enter_crop": "१. तुमचे पीक प्रविष्ट करा:",
        "crop_stage": "२. पिकाचा टप्पा निवडा:",
        "problem_desc": "३. समस्येचे वर्णन करा (उदा. 'खालच्या पानांवर पिवळे डाग'):",
        "goal": "४. तुमचे प्राथमिक ध्येय काय आहे?",
        "get_plan_button": "विशेषज्ञ योजना तयार करा",
        "ai_spinner": "🤖 कृषीनेट एआय तुमच्या परिस्थितीचे विश्लेषण करत आहे...",
        "expert_plan_header": "तुमची सानुकूल कृती योजना:",
        "listen_plan": "ही योजना ऐका",
        "audio_spinner": "ऑडिओ तयार होत आहे...",
        "audio_error": "क्षमस्व, ऑडिओ तयार करता आला नाही.",
        "chatbot_header": "💬 त्वरित गप्पा",
        "chat_input_placeholder": "एक त्वरित प्रश्न विचारा...",
    },
    "gu": {
        "header": "કૃષિમિત્ર",
        "subheader": "ભારતમાં સ્માર્ટ ખેતીના નિર્ણયો માટે તમારા એઆઈ-સંચાલિત સહાયક.",
        "bhashabuddy_header": "ભાષાબડી",
        "choose_language": "ભાષા પસંદ કરો:",
        "sidebar_info": "સંપૂર્ણ અનુવાદિત અનુભવ માટે ભાષા પસંદ કરો.",
        "tab_expert_diagnosis": "👩‍⚕️ નિષ્ણાત નિદાન",
        "tab_mandi": "📈 મંડીના ભાવ",
        "tab_health": "🌿 પાકનું આરોગ્ય",
        "tab_schemes": "📜 સરકારી યોજનાઓ",
        "tab_recommendations": "🌍 પાકની ભલામણો",
        "expert_header": "🧠 નિષ્ણાત નિદાન અને ઉત્પાદકતા યોજના",
        "expert_desc": "અમારા એઆઈ કૃષિવિજ્ઞાની પાસેથી વિગતવાર કાર્ય યોજના મેળવવા માટે તમારા પાકની પરિસ્થિતિનું વર્ણન કરો.",
        "enter_crop": "૧. તમારો પાક દાખલ કરો:",
        "crop_stage": "૨. પાકનો તબક્કો પસંદ કરો:",
        "problem_desc": "૩. સમસ્યાનું વર્ણન કરો (દા.ત., 'નીચલા પાંદડા પર પીળા ડાઘ'):",
        "goal": "૪. તમારું પ્રાથમિક લક્ષ્ય શું છે?",
        "get_plan_button": "નિષ્ણાત યોજના બનાવો",
        "ai_spinner": "🤖 કૃષિનેટ એઆઈ તમારી પરિસ્થિતિનું વિશ્લેષણ કરી રહ્યું છે...",
        "expert_plan_header": "તમારી કસ્ટમ કાર્ય યોજના:",
        "listen_plan": "આ યોજના સાંભળો",
        "audio_spinner": "ઓડિયો જનરેટ કરી રહ્યું છે...",
        "audio_error": "માફ કરશો, ઓડિયો જનરેટ કરી શકાયો નથી.",
        "chatbot_header": "💬 ઝડપી ચેટ",
        "chat_input_placeholder": "એક ઝડપી પ્રશ્ન પૂછો...",
    },
    "bn": {
        "header": "কৃষিমিত্র",
        "subheader": "ভারতে স্মার্ট কৃষি সিদ্ধান্তের জন্য আপনার এআই-চালিত সহকারী।",
        "bhashabuddy_header": "ভাষাসাথী",
        "choose_language": "ভাষা নির্বাচন করুন:",
        "sidebar_info": "একটি সম্পূর্ণ অনূদিত অভিজ্ঞতার জন্য একটি ভাষা নির্বাচন করুন।",
        "tab_expert_diagnosis": "👩‍⚕️ বিশেষজ্ঞ নির্ণয়",
        "tab_mandi": "📈 মন্ডি দর",
        "tab_health": "🌿 ফসল স্বাস্থ্য",
        "tab_schemes": "📜 সরকারি প্রকল্প",
        "tab_recommendations": "🌍 ফসল সুপারিশ",
        "expert_header": "🧠 বিশেষজ্ঞ নির্ণয় ও উৎপাদনশীলতা পরিকল্পনা",
        "expert_desc": "আমাদের এআই কৃষিবিদের কাছ থেকে একটি বিস্তারিত কর্ম পরিকল্পনা পেতে আপনার ফসলের পরিস্থিতি বর্ণনা করুন।",
        "enter_crop": "১. আপনার ফসল লিখুন:",
        "crop_stage": "২. ফসলের পর্যায় নির্বাচন করুন:",
        "problem_desc": "৩. সমস্যা বর্ণনা করুন (যেমন, 'নিচের পাতায় হলুদ দাগ'):",
        "goal": "৪. আপনার প্রাথমিক লক্ষ্য কি?",
        "get_plan_button": "বিশেষজ্ঞ পরিকল্পনা তৈরি করুন",
        "ai_spinner": "🤖 কৃষিনেট এআই আপনার পরিস্থিতি বিশ্লেষণ করছে...",
        "expert_plan_header": "আপনার কাস্টম কর্ম পরিকল্পনা:",
        "listen_plan": "এই পরিকল্পনাটি শুনুন",
        "audio_spinner": "অডিও তৈরি হচ্ছে...",
        "audio_error": "দুঃখিত, অডিও তৈরি করা যায়নি।",
        "chatbot_header": "💬 দ্রুত চ্যাট",
        "chat_input_placeholder": "একটি দ্রুত প্রশ্ন জিজ্ঞাসা করুন...",
    },
    "ta": {
        "header": "கிருஷிமித்ரா",
        "subheader": "இந்தியாவில் ஸ்மார்ட் விவசாய முடிவுகளுக்கு உங்கள் AI-இயங்கும் உதவியாளர்.",
        "bhashabuddy_header": "பாஷாபட்டி",
        "choose_language": "மொழியைத் தேர்ந்தெடுக்கவும்:",
        "sidebar_info": "முழுமையாக மொழிபெயர்க்கப்பட்ட அனுபவத்திற்கு ஒரு மொழியைத் தேர்ந்தெடுக்கவும்.",
        "tab_expert_diagnosis": "👩‍⚕️ நிபுணர் கண்டறிதல்",
        "tab_mandi": "📈 மண்டி விலைகள்",
        "tab_health": "🌿 பயிர் ஆரோக்கியம்",
        "tab_schemes": "📜 அரசாங்க திட்டங்கள்",
        "tab_recommendations": "🌍 பயிர் பரிந்துரைகள்",
        "expert_header": "🧠 நிபுணர் கண்டறிதல் மற்றும் உற்பத்தித்திறன் திட்டம்",
        "expert_desc": "எங்கள் AI விவசாய விஞ்ஞானியிடமிருந்து விரிவான செயல் திட்டத்தைப் பெற உங்கள் பயிர் நிலையை விவரிக்கவும்.",
        "enter_crop": "1. உங்கள் பயிரை உள்ளிடவும்:",
        "crop_stage": "2. பயிர் நிலையைத் தேர்ந்தெடுக்கவும்:",
        "problem_desc": "3. சிக்கலை விவரிக்கவும் (எ.கா., 'கீழ் இலைகளில் மஞ்சள் புள்ளிகள்'):",
        "goal": "4. உங்கள் முதன்மை இலக்கு என்ன?",
        "get_plan_button": "நிபுணர் திட்டத்தை உருவாக்கவும்",
        "ai_spinner": "🤖 கிருஷிநெட் AI உங்கள் நிலையை பகுப்பாய்வு செய்கிறது...",
        "expert_plan_header": "உங்கள் தனிப்பயன் செயல் திட்டம்:",
        "listen_plan": "இந்தத் திட்டத்தைக் கேட்கவும்",
        "audio_spinner": "ஆடியோ உருவாக்கப்படுகிறது...",
        "audio_error": "மன்னிக்கவும், ஆடியோவை உருவாக்க முடியவில்லை.",
        "chatbot_header": "💬 விரைவான அரட்டை",
        "chat_input_placeholder": "ஒரு விரைவான கேள்வியைக் கேட்கவும்...",
    },
    "te": {
        "header": "కృషిమిత్ర",
        "subheader": "భారతదేశంలో స్మార్ట్ వ్యవసాయ నిర్ణయాల కోసం మీ AI-ఆధారిత సహాయకుడు.",
        "bhashabuddy_header": "భాషాబడ్డీ",
        "choose_language": "భాషను ఎంచుకోండి:",
        "sidebar_info": "పూర్తిగా అనువదించబడిన అనుభవం కోసం ఒక భాషను ఎంచుకోండి.",
        "tab_expert_diagnosis": "👩‍⚕️ నిపుణుల నిర్ధారణ",
        "tab_mandi": "📈 మండి ధరలు",
        "tab_health": "🌿 పంట ఆరోగ్యం",
        "tab_schemes": "📜 ప్రభుత్వ పథకాలు",
        "tab_recommendations": "🌍 పంట సిఫార్సులు",
        "expert_header": "🧠 నిపుణుల నిర్ధారణ మరియు ఉత్పాదకత ప్రణాళిక",
        "expert_desc": "మా AI వ్యవసాయ శాస్త్రవేత్త నుండి వివరణాత్మక కార్యాచరణ ప్రణాళికను పొందడానికి మీ పంట పరిస్థితిని వివరించండి.",
        "enter_crop": "1. మీ పంటను నమోదు చేయండి:",
        "crop_stage": "2. పంట దశను ఎంచుకోండి:",
        "problem_desc": "3. సమస్యను వివరించండి (ఉదా., 'దిగువ ఆకులపై పసుపు మచ్చలు'):",
        "goal": "4. మీ ప్రాథమిక లక్ష్యం ఏమిటి?",
        "get_plan_button": "నిపుణుల ప్రణాళికను రూపొందించండి",
        "ai_spinner": "🤖 కృషిநெட் AI మీ పరిస్థితిని విశ్లేషిస్తోంది...",
        "expert_plan_header": "మీ కస్టమ్ కార్యాచరణ ప్రణాళిక:",
        "listen_plan": "ఈ ప్రణాళికను వినండి",
        "audio_spinner": "ఆడియో సృష్టించబడుతోంది...",
        "audio_error": "క్షమించండి, ఆడియోను సృష్టించడం సాధ్యం కాలేదు.",
        "chatbot_header": "💬 త్వరిత చాట్",
        "chat_input_placeholder": "ఒక శీఘ్ర ప్రశ్న అడగండి...",
    },
    "kn": {
        "header": "ಕೃಷಿಮಿತ್ರ",
        "subheader": "ಭಾರತದಲ್ಲಿ ಸ್ಮಾರ್ಟ್ ಕೃಷಿ ನಿರ್ಧಾರಗಳಿಗಾಗಿ ನಿಮ್ಮ AI-ಚಾಲಿತ ಸಹಾಯಕ.",
        "bhashabuddy_header": "ಭಾಷಾಬಡ್ಡಿ",
        "choose_language": "ಭಾಷೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ:",
        "sidebar_info": "ಸಂಪೂರ್ಣ ಅನುವಾದಿತ ಅನುಭವಕ್ಕಾಗಿ ಒಂದು ಭಾಷೆಯನ್ನು ಆಯ್ಕೆಮಾಡಿ.",
        "tab_expert_diagnosis": "👩‍⚕️ ತಜ್ಞರ ರೋಗನಿರ್ಣಯ",
        "tab_mandi": "📈 ಮಂಡಿ ಬೆಲೆಗಳು",
        "tab_health": "🌿 ಬೆಳೆ ಆರೋಗ್ಯ",
        "tab_schemes": "📜 ಸರ್ಕಾರಿ ಯೋಜನೆಗಳು",
        "tab_recommendations": "🌍 ಬೆಳೆ ಶಿಫಾರಸುಗಳು",
        "expert_header": "🧠 ತಜ್ಞರ ರೋಗನಿರ್ಣಯ ಮತ್ತು ಉತ್ಪಾದಕತೆ ಯೋಜನೆ",
        "expert_desc": "ನಮ್ಮ AI ಕೃಷಿ ವಿಜ್ಞಾನಿಯಿಂದ ವಿವರವಾದ ಕ್ರಿಯಾ ಯೋಜನೆಯನ್ನು ಪಡೆಯಲು ನಿಮ್ಮ ಬೆಳೆ ಪರಿಸ್ಥಿತಿಯನ್ನು ವಿವರಿಸಿ.",
        "enter_crop": "1. ನಿಮ್ಮ ಬೆಳೆಯನ್ನು ನಮೂದಿಸಿ:",
        "crop_stage": "2. ಬೆಳೆ ಹಂತವನ್ನು ಆಯ್ಕೆಮಾಡಿ:",
        "problem_desc": "3. ಸಮಸ್ಯೆಯನ್ನು ವಿವರಿಸಿ (ಉದಾ., 'ಕೆಳಗಿನ ಎಲೆಗಳ ಮೇಲೆ ಹಳದಿ ಚುಕ್ಕೆಗಳು'):",
        "goal": "4. ನಿಮ್ಮ ಪ್ರಾಥಮಿಕ ಗುರಿ ಏನು?",
        "get_plan_button": "ತಜ್ಞರ ಯೋಜನೆಯನ್ನು ರಚಿಸಿ",
        "ai_spinner": "🤖 ಕೃಷಿನೆಟ್ AI ನಿಮ್ಮ ಪರಿಸ್ಥಿತಿಯನ್ನು ವಿಶ್ಲೇಷಿಸುತ್ತಿದೆ...",
        "expert_plan_header": "ನಿಮ್ಮ ಕಸ್ಟಮ್ ಕ್ರಿಯಾ ಯೋಜನೆ:",
        "listen_plan": "ಈ ಯೋಜನೆಯನ್ನು ಕೇಳಿ",
        "audio_spinner": "ಆಡಿಯೋ ರಚಿಸಲಾಗುತ್ತಿದೆ...",
        "audio_error": "ಕ್ಷಮಿಸಿ, ಆಡಿಯೋ ರಚಿಸಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ.",
        "chatbot_header": "💬 ತ್ವರಿತ ಚಾಟ್",
        "chat_input_placeholder": "ಒಂದು ತ್ವರಿತ ಪ್ರಶ್ನೆ ಕೇಳಿ...",
    },
    "pa": {
        "header": "ਕ੍ਰਿਸ਼ੀਮਿੱਤਰ",
        "subheader": "ਭਾਰਤ ਵਿੱਚ ਸਮਾਰਟ ਖੇਤੀ ਦੇ ਫੈਸਲਿਆਂ ਲਈ ਤੁਹਾਡਾ AI-ਸੰਚਾਲਿਤ ਸਹਾਇਕ।",
        "bhashabuddy_header": "ਭਾਸ਼ਾਬੱਡੀ",
        "choose_language": "ਭਾਸ਼ਾ ਚੁਣੋ:",
        "sidebar_info": "ਪੂਰੀ ਤਰ੍ਹਾਂ ਅਨੁਵਾਦ ਕੀਤੇ ਅਨੁਭਵ ਲਈ ਇੱਕ ਭਾਸ਼ਾ ਚੁਣੋ।",
        "tab_expert_diagnosis": "👩‍⚕️ ਮਾਹਰ ਨਿਦਾਨ",
        "tab_mandi": "📈 ਮੰਡੀ ਦੀਆਂ ਕੀਮਤਾਂ",
        "tab_health": "🌿 ਫਸਲ ਦੀ ਸਿਹਤ",
        "tab_schemes": "📜 ਸਰਕਾਰੀ ਯੋਜਨਾਵਾਂ",
        "tab_recommendations": "🌍 ਫਸਲ ਦੀਆਂ ਸਿਫਾਰਸ਼ਾਂ",
        "expert_header": "🧠 ਮਾਹਰ ਨਿਦਾਨ ਅਤੇ ਉਤਪਾਦਕਤਾ ਯੋਜਨਾ",
        "expert_desc": "ਸਾਡੇ AI ਖੇਤੀ ਵਿਗਿਆਨੀ ਤੋਂ ਵਿਸਤ੍ਰਿਤ ਕਾਰਜ ਯੋਜਨਾ ਪ੍ਰਾਪਤ ਕਰਨ ਲਈ ਆਪਣੀ ਫਸਲ ਦੀ ਸਥਿਤੀ ਦਾ ਵਰਣਨ ਕਰੋ।",
        "enter_crop": "1. ਆਪਣੀ ਫਸਲ ਦਾਖਲ ਕਰੋ:",
        "crop_stage": "2. ਫਸਲ ਦਾ ਪੜਾਅ ਚੁਣੋ:",
        "problem_desc": "3. ਸਮੱਸਿਆ ਦਾ ਵਰਣਨ ਕਰੋ (ਜਿਵੇਂ, 'ਹੇਠਲੇ ਪੱਤਿਆਂ 'ਤੇ ਪੀਲੇ ਧੱਬੇ'):",
        "goal": "4. ਤੁਹਾਡਾ ਮੁੱਖ ਟੀਚਾ ਕੀ ਹੈ?",
        "get_plan_button": "ਮਾਹਰ ਯੋਜਨਾ ਬਣਾਓ",
        "ai_spinner": "🤖 ਕ੍ਰਿਸ਼ੀਨੈੱਟ AI ਤੁਹਾਡੀ ਸਥਿਤੀ ਦਾ ਵਿਸ਼ਲੇਸ਼ਣ ਕਰ ਰਿਹਾ ਹੈ...",
        "expert_plan_header": "ਤੁਹਾਡੀ ਕਸਟਮ ਕਾਰਜ ਯੋਜਨਾ:",
        "listen_plan": "ਇਸ ਯੋਜਨਾ ਨੂੰ ਸੁਣੋ",
        "audio_spinner": "ਆਡੀਓ ਬਣਾਇਆ ਜਾ ਰਿਹਾ ਹੈ...",
        "audio_error": "ਮਾਫ ਕਰਨਾ, ਆਡੀਓ ਨਹੀਂ ਬਣਾਇਆ ਜਾ ਸਕਿਆ।",
        "chatbot_header": "� ਤੁਰੰਤ ਗੱਲਬਾਤ",
        "chat_input_placeholder": "ਇੱਕ ਤੁਰੰਤ ਸਵਾਲ ਪੁੱਛੋ...",
    }
    
}

# --- UI Components ---

with st.sidebar:
    st.header("BhashaBuddy (भाषाबडी)")
    # --- EXPANDED LANGUAGE OPTIONS ---
    language_options = {
        "English": "en", "हिन्दी (Hindi)": "hi", "বাংলা (Bengali)": "bn",
        "తెలుగు (Telugu)": "te", "मराठी (Marathi)": "mr", "தமிழ் (Tamil)": "ta",
        "ગુજરાતી (Gujarati)": "gu", "ಕನ್ನಡ (Kannada)": "kn", "ਪੰਜਾਬੀ (Punjabi)": "pa"
    }
    selected_language_name = st.selectbox("Choose Language:", list(language_options.keys()))
    selected_language_code = language_options.get(selected_language_name, "en")
    t = translations.get(selected_language_code, translations["en"])
    st.markdown("---")
    st.info(t["sidebar_info"])

st.title(f"🌾 {t['header']}")
st.markdown(f"#### {t['subheader']}")

# --- Main Content Area using Tabs ---
tab1, tab2, tab3, tab4, tab5 = st.tabs([t["tab_expert_diagnosis"], t["tab_mandi"], t["tab_health"], t["tab_schemes"], t["tab_recommendations"]])

# --- Tab 1: Expert Diagnosis (Fully Dynamic) ---
with tab1:
    st.header(t["expert_header"])
    st.markdown(t["expert_desc"])
    
    # Create tabs for different expert features
    expert_tabs = st.tabs(["🔧 Diagnosis & Plan", "💬 Expert Chatbot", "📚 Knowledge Base"])
    
    # --- Tab 1.1: Diagnosis & Plan ---
    with expert_tabs[0]:
        col1, col2 = st.columns([1, 1])
        
        with col1:
            st.subheader("📋 Enter Crop Details")
            
            # Dynamic crop selector
            available_crops = ["Tomato", "Rice", "Wheat", "Cotton", "Corn", "Potato", "Sugarcane", "Soybean", "Groundnut", "Chilli"]
            expert_crop = st.selectbox(
                t["enter_crop"],
                available_crops,
                help="Select the crop you want expert advice on"
            )
            
            # Dynamic crop stages based on selected crop
            crop_stages = ["Sowing", "Germination", "Vegetative Growth", "Flowering", "Fruit Development", "Maturation", "Harvesting"]
            expert_stage = st.selectbox(
                t["crop_stage"],
                crop_stages,
                help="Select the current growth stage of your crop"
            )
            
            # Detailed problem description
            st.subheader("🔍 Problem/Concern")
            expert_problem = st.text_area(
                t["problem_desc"],
                "Yellow spots with brown edges on lower leaves.",
                height=100,
                help="Describe the issue affecting your crop in detail"
            )
            
            # Dynamic goals
            goals = [
                "🌱 Increase Yield",
                "✨ Improve Quality", 
                "💰 Reduce Costs",
                "🐛 Control Pests",
                "🦠 Control Diseases",
                "💧 Water Management",
                "🥗 Nutrient Management",
                "🌞 Sunlight Optimization"
            ]
            expert_goal = st.selectbox(
                t["goal"],
                goals,
                help="What is your primary goal?"
            )
            
            # Additional parameters
            st.subheader("📊 Additional Info")
            
            col_area, col_exp = st.columns(2)
            with col_area:
                farm_size = st.number_input(
                    "Farm Size (acres):",
                    value=1.0,
                    min_value=0.1,
                    max_value=1000.0,
                    step=0.5
                )
            
            with col_exp:
                farmer_exp = st.select_slider(
                    "Your Experience Level:",
                    options=["Beginner", "Intermediate", "Advanced", "Expert"],
                    value="Intermediate"
                )
            
            # Budget preference
            budget = st.slider(
                "Budget for Treatment (₹):",
                min_value=0,
                max_value=50000,
                value=5000,
                step=500
            )
        
        with col2:
            st.subheader("📈 Generate Expert Plan")
            
            # Display selected parameters summary
            with st.container(border=True):
                st.markdown("**Your Profile:**")
                st.markdown(f"""
                - **Crop:** {expert_crop}
                - **Stage:** {expert_stage}
                - **Goal:** {expert_goal}
                - **Farm Size:** {farm_size} acres
                - **Experience:** {farmer_exp}
                - **Budget:** ₹{budget:,}
                """)
            
            st.markdown("---")
            
            # Generate button
            if st.button("🤖 Generate Expert Plan", width="stretch", type="primary", key="gen_plan"):
                api_endpoint = f"{BACKEND_URL}/api/v1/expert_advice"
                payload = {
                    "crop": expert_crop,
                    "crop_stage": expert_stage,
                    "problem_description": expert_problem,
                    "goal": expert_goal.split()[-1] if " " in expert_goal else expert_goal,
                    "farm_size": farm_size,
                    "experience_level": farmer_exp,
                    "budget": budget,
                    "lang": selected_language_code
                }
                
                try:
                    with st.spinner("🤖 AI Expert is analyzing your farm... Please wait..."):
                        response = requests.post(api_endpoint, json=payload, timeout=60)
                        response.raise_for_status()
                        data = response.json()
                        
                        # Store result in session state for reuse
                        st.session_state.expert_plan = data.get("expert_plan", "No plan generated.")
                        st.session_state.plan_generated = True
                        st.rerun()
                
                except requests.exceptions.RequestException as e:
                    st.error(f"❌ Connection Error: {str(e)}")
        
        # Display generated plan if available
        if st.session_state.get("plan_generated") and st.session_state.get("expert_plan"):
            st.markdown("---")
            st.subheader("📋 Your Personalized Expert Plan")
            
            plan_col1, plan_col2 = st.columns([3, 1])
            
            with plan_col1:
                st.markdown(st.session_state.expert_plan)
            
            with plan_col2:
                st.markdown("**Actions:**")
                if st.button("🔄 Regenerate", width="stretch"):
                    st.session_state.plan_generated = False
                    st.rerun()
                
                if st.button("💾 Save Plan", width="stretch"):
                    st.success("✅ Plan saved to session!")
                
                if st.button("🎤 Listen Plan", width="stretch"):
                    expert_plan_text = st.session_state.expert_plan
                    if expert_plan_text:
                        with st.spinner("🔊 Generating audio..."):
                            tts_params = {"text": expert_plan_text[:500], "lang": selected_language_code}
                            try:
                                audio_response = requests.get(f"{BACKEND_URL}/api/v1/generate_audio", params=tts_params, timeout=30)
                                if audio_response.status_code == 200:
                                    st.audio(BytesIO(audio_response.content), format='audio/mpeg')
                                else:
                                    st.error("❌ Audio generation failed")
                            except:
                                st.error("❌ Could not generate audio")
    
    # --- Tab 1.2: Expert Chatbot ---
    with expert_tabs[1]:
        st.subheader("💬 Chat with AI Agricultural Expert")
        
        # Chat history
        if "chat_history" not in st.session_state:
            st.session_state.chat_history = []
        
        # Display chat messages
        for message in st.session_state.chat_history:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
        
        # Chat input
        if prompt := st.chat_input("Ask your agricultural question...", key="expert_chat_input"):
            # Add user message to history
            st.session_state.chat_history.append({"role": "user", "content": prompt})
            
            with st.chat_message("user"):
                st.markdown(prompt)
            
            # Get AI response
            try:
                with st.spinner("🤔 Expert is thinking..."):
                    response = requests.post(
                        f"{BACKEND_URL}/api/v1/chatbot",
                        json={
                            "user_message": prompt,
                            "language": selected_language_code,
                            "context": "agricultural_expert"
                        },
                        timeout=30
                    )
                    response.raise_for_status()
                    assistant_response = response.json().get("response", "Unable to process your question.")
                    
                    # Add assistant message to history
                    st.session_state.chat_history.append({"role": "assistant", "content": assistant_response})
                    
                    with st.chat_message("assistant"):
                        st.markdown(assistant_response)
            except:
                st.error("❌ Failed to get response from expert")
    
    # --- Tab 1.3: Knowledge Base ---
    with expert_tabs[2]:
        st.subheader("📚 Agricultural Knowledge Base")
        
        kb_col1, kb_col2 = st.columns(2)
        
        with kb_col1:
            st.markdown("**Quick Tips by Crop:**")
            kb_crop = st.selectbox(
                "Select a crop",
                available_crops,
                key="kb_crop"
            )
            
            if st.button("📖 Get Crop Guide", width="stretch"):
                try:
                    response = requests.get(
                        f"{BACKEND_URL}/api/v1/crop_info/{kb_crop.lower()}",
                        timeout=30
                    )
                    if response.status_code == 200:
                        crop_data = response.json()
                        st.json(crop_data)
                    else:
                        st.info(f"No specific guide available for {kb_crop}. Check with local agriculture office.")
                except:
                    st.info("Knowledge base not available at this moment.")
        
        with kb_col2:
            st.markdown("**Common Agricultural Issues:**")
            common_issues = [
                "🌱 Yellowing Leaves",
                "🐛 Pest Infestation",
                "💧 Waterlogging",
                "☀️ Drought Stress",
                "🍂 Early Leaf Fall",
                "🦠 Fungal Diseases",
                "⚠️ Nutrient Deficiency",
                "🌡️ Temperature Stress"
            ]
            
            selected_issue = st.selectbox(
                "Select an issue",
                common_issues,
                key="kb_issue"
            )
            
            if st.button("💡 Get Solutions", width="stretch"):
                st.info(f"""
                **Solutions for {selected_issue.split()[-1]}:**
                
                1. Identify the specific cause
                2. Consult local agricultural extension office
                3. Consider organic solutions first
                4. Monitor crop regularly
                5. Document changes for future reference
                """)


# --- Tab 2: Mandi Prices ---
with tab2:
    st.header(t.get("tab_mandi", "📈 Mandi Prices"))
    
    # Show available states hint
    st.info("💡 Enter any Indian state name (e.g., Rajasthan, Punjab, Maharashtra, Tamil Nadu, Gujarat, etc.)")
    
    mandi_state = st.text_input("Enter State Name:", "Rajasthan", key="mandi_state", placeholder="Type state name here...")
    mandi_commodity = st.text_input("Enter Commodity:", "Wheat", key="mandi_commodity", placeholder="e.g., Wheat, Rice, Cotton...")
    
    if st.button("Get Mandi Prices", key="get_mandi"):
        try:
            with st.spinner("Fetching mandi prices for all markets in " + mandi_state + "..."):
                resp = requests.get(f"{BACKEND_URL}/api/v1/mandi_prices", params={"state": mandi_state, "commodity": mandi_commodity}, timeout=30)
                resp.raise_for_status()
                data = resp.json()

                if data.get("error"):
                    st.error("❌ " + str(data.get("error")))
                else:
                    st.subheader("📊 Summary")
                    st.success(data.get("summary", "No summary available."))

                    # Display commodity prices if available
                    if data.get("commodity_prices"):
                        comp = data["commodity_prices"]
                        st.subheader(f"💰 {mandi_commodity.title()} Market Rates")
                        c1, c2, c3, c4 = st.columns(4)
                        c1.metric("Minimum", f"₹{comp.get('min', 0)}")
                        c2.metric("Maximum", f"₹{comp.get('max', 0)}")
                        c3.metric("Average", f"₹{comp.get('avg', 0)}")
                        c4.metric("Unit", comp.get('unit', ''))

                    # Display mandi information
                    mandis = data.get("mandis", [])
                    if mandis:
                        import pandas as _pd
                        import statistics as _stats
                        df = _pd.DataFrame(mandis)
                        
                        # Select columns to display
                        display_cols = ["market_name", "district", "contact", "sells_this_commodity", "modal_price"]
                        available_cols = [col for col in display_cols if col in df.columns]
                        df_display = df[available_cols].copy()
                        
                        df_display = df_display.rename(columns={
                            "market_name": "Market", 
                            "district": "District", 
                            "contact": "Contact",
                            "sells_this_commodity": "Has Commodity",
                            "modal_price": "Price (₹/qtl)"
                        })
                        
                        # Convert boolean to emoji
                        if "Has Commodity" in df_display.columns:
                            df_display["Has Commodity"] = df_display["Has Commodity"].apply(lambda x: "✅ Yes" if x else "❌ No")
                        
                        st.subheader("🏪 Available Markets")

                        # Basic statistics
                        try:
                            price_vals = [float(p) for p in df_display["Price (₹/qtl)"] if p]
                            best_price = max(price_vals) if price_vals else None
                            worst_price = min(price_vals) if price_vals else None
                            avg_price = int(_stats.mean(price_vals)) if price_vals else None
                        except Exception:
                            best_price = worst_price = avg_price = None

                        c1, c2, c3 = st.columns(3)
                        c1.metric("Highest Rate", f"₹{int(best_price)}/qtl" if best_price else "N/A")
                        c2.metric("Lowest Rate", f"₹{int(worst_price)}/qtl" if worst_price else "N/A")
                        c3.metric("Average Rate", f"₹{avg_price}/qtl" if avg_price else "N/A")

                        st.markdown(f"**Total markets in {mandi_state}:** {len(df_display)}")

                        # Show all markets
                        st.dataframe(df_display, width="stretch")

                        # Price distribution chart
                        try:
                            chart_df = df.sort_values(by="modal_price", ascending=False).head(10)[["market_name", "modal_price"]].set_index("market_name")["modal_price"]
                            st.subheader("📈 Top 10 Markets by Price")
                            st.bar_chart(chart_df)
                        except Exception:
                            pass
                    else:
                        st.info("No market data available for this commodity in " + mandi_state)

        except requests.exceptions.RequestException as e:
            st.error(f"❌ Could not fetch mandi prices: {e}")


# --- Tab 3: Crop Health ---
with tab3:
    st.header(t.get("tab_health", "🌿 Crop Health"))
    st.markdown("**Comprehensive crop health management system with disease detection, monitoring, and guidance.**")
    
    # Add tabs for different crop health features
    health_tabs = st.tabs(["🔍 Disease Detection", "📊 Crop Health Status", "ℹ️ Disease Guide"])
    
    with health_tabs[0]:  # Disease Detection Tab
        st.subheader("🔍 AI-Powered Disease Detection")
        
        # Image upload section
        uploaded_file = st.file_uploader("Choose a crop image to diagnose (JPG, PNG, JPEG)", type=["jpg", "jpeg", "png"], key="disease_upload")
        
        if uploaded_file is not None:
            # Display uploaded image
            col1, col2 = st.columns([1, 1])
            with col1:
                st.image(uploaded_file, caption="Uploaded Image")
            
            with col2:
                st.info("📸 **Image Preview**\n\n" + 
                       f"File: {uploaded_file.name}\n" +
                       f"Size: {uploaded_file.size / 1024:.1f} KB\n" +
                       f"Type: {uploaded_file.type}")
            
            # Crop type selection with description
            st.markdown("---")
            col1, col2 = st.columns([2, 1])
            with col1:
                crop_type = st.selectbox(
                    "Select crop type (for better disease detection accuracy):",
                    ["🍅 Tomato", "🍚 Rice", "🌾 Wheat", "🌻 Cotton"],
                    help="Select the type of crop in your image to improve diagnosis accuracy"
                )
                crop_name = crop_type.split()[-1]  # Extract crop name
            
            with col2:
                st.markdown("**Crop Details:**")
                st.info(f"📍 {crop_type}")
            
            # Disease severity selector
            st.markdown("---")
            severity = st.select_slider(
                "Visual assessment of disease severity (if visible):",
                options=["None", "Mild", "Moderate", "Severe"],
                value="Mild"
            )
            
            # Analyze button
            if st.button("🔍 Analyze Image for Diseases", type="primary", width="stretch"):
                try:
                    with st.spinner("🤖 Analyzing image using ML model... This may take a moment..."):
                        files = {"image": (uploaded_file.name, uploaded_file.getvalue(), uploaded_file.type)}
                        resp = requests.post(f"{BACKEND_URL}/api/v1/detect_disease", files=files, timeout=30)
                        resp.raise_for_status()
                        result = resp.json()
                        
                        # Check for errors in response
                        if result.get("status") == "failure" or "error" in result:
                            st.error(f"❌ Analysis failed: {result.get('error', 'Unknown error')}")
                        else:
                            # Display results
                            st.success("✅ Analysis Complete!")
                            
                            # Disease detection card
                            disease = result.get('detected_disease', 'Unknown')
                            confidence = result.get('confidence_score', 0)
                            crop_type_result = result.get('crop_type', crop_name)
                            
                            # Color code confidence
                            if confidence >= 0.8:
                                confidence_color = "🟢"
                                confidence_text = "High"
                            elif confidence >= 0.6:
                                confidence_color = "🟡"
                                confidence_text = "Medium"
                            else:
                                confidence_color = "🔴"
                                confidence_text = "Low"
                            
                            # Status indicator
                            is_healthy = disease == "Healthy Plant"
                            status_color = "✅ Healthy" if is_healthy else "⚠️ Diseased"
                            
                            col1, col2, col3 = st.columns(3)
                            with col1:
                                st.metric("Detected Disease", disease)
                            with col2:
                                st.metric("Confidence", f"{confidence:.1%}", f"{confidence_color} {confidence_text}")
                            with col3:
                                st.metric("Status", status_color)
                            
                            if not is_healthy:
                                # Disease details container
                                st.markdown("---")
                                
                                # Main disease info card
                                with st.container():
                                    disease_col1, disease_col2 = st.columns([2, 1])
                                    
                                    with disease_col1:
                                        st.subheader(f"📋 Disease Analysis: {disease}")
                                        
                                        description = result.get('description', 'No description available')
                                        st.markdown(f"**What it is:** {description}")
                                        
                                        # Crop type info
                                        st.markdown(f"**Affected Crop:** {crop_type_result.capitalize()}")
                                        
                                        # User-selected severity
                                        st.markdown(f"**Severity Level:** {severity}")
                                    
                                    with disease_col2:
                                        # Risk assessment
                                        if severity == "Severe":
                                            risk_color = "🔴"
                                            risk_text = "HIGH RISK"
                                        elif severity == "Moderate":
                                            risk_color = "🟠"
                                            risk_text = "MEDIUM RISK"
                                        else:
                                            risk_color = "🟡"
                                            risk_text = "LOW RISK"
                                        
                                        st.markdown(f"**Risk Level:** {risk_color} {risk_text}")
                                        st.info(f"**Action Required:** Immediate treatment recommended")
                                
                                # Symptoms section
                                st.markdown("---")
                                st.subheader("⚠️ Observable Symptoms")
                                symptoms = result.get('symptoms', [])
                                if symptoms:
                                    symptom_cols = st.columns(len(symptoms) if len(symptoms) <= 3 else 3)
                                    for idx, symptom in enumerate(symptoms):
                                        with symptom_cols[idx % len(symptom_cols)]:
                                            st.markdown(f"• {symptom}")
                                else:
                                    st.info("No specific symptoms identified.")
                                
                                # Treatment options - side by side
                                st.markdown("---")
                                st.subheader("💊 Treatment & Management Options")
                                
                                treat_organic, treat_chemical = st.columns(2)
                                
                                with treat_organic:
                                    with st.container(border=True):
                                        st.markdown("### 🌱 Organic Remedies")
                                        org = result.get('organic_remedies', [])
                                        if org:
                                            for idx, item in enumerate(org, 1):
                                                st.markdown(f"**{idx}.** {item}")
                                        else:
                                            st.info("No organic remedies needed.")
                                
                                with treat_chemical:
                                    with st.container(border=True):
                                        st.markdown("### ⚗️ Chemical Solutions")
                                        chem = result.get('chemical_solutions', [])
                                        if chem:
                                            for idx, item in enumerate(chem, 1):
                                                st.markdown(f"**{idx}.** {item}")
                                        else:
                                            st.info("No chemical solutions needed.")
                                
                                # Prevention & recovery
                                st.markdown("---")
                                st.subheader("🛡️ Prevention & Management")
                                
                                prev_col1, prev_col2 = st.columns(2)
                                
                                with prev_col1:
                                    prevention = result.get('prevention', 'Maintain regular crop monitoring')
                                    st.markdown(f"**Prevention Strategy:**\n\n{prevention}")
                                
                                with prev_col2:
                                    cost = result.get('cost_estimate', 'Contact local extension office')
                                    duration = result.get('duration', '7-14 days')
                                    st.markdown(f"**Estimated Timeline:** {duration}\n\n**Treatment Cost:** {cost}")
                                
                                # Action items
                                st.markdown("---")
                                st.subheader("📌 Recommended Actions")
                                
                                actions = []
                                if severity == "Severe":
                                    actions = [
                                        "Isolate affected plants immediately to prevent spread",
                                        "Remove and destroy heavily infected plant parts",
                                        "Start treatment immediately (both organic and chemical)",
                                        "Monitor adjacent plants closely daily",
                                        "Contact local agricultural extension office for expert advice"
                                    ]
                                elif severity == "Moderate":
                                    actions = [
                                        "Begin treatment with recommended organic/chemical solutions",
                                        "Monitor plant condition every 2-3 days",
                                        "Improve air circulation around plants",
                                        "Follow treatment schedule strictly"
                                    ]
                                else:
                                    actions = [
                                        "Monitor plant for symptom progression",
                                        "Apply preventive treatments if available",
                                        "Maintain good crop hygiene",
                                        "Keep the disease from spreading"
                                    ]
                                
                                for idx, action in enumerate(actions, 1):
                                    st.markdown(f"**{idx}.** {action}")
                            
                            else:
                                # Healthy plant message
                                st.markdown("---")
                                with st.container(border=True):
                                    st.success("🎉 **Good News!** Your crop appears to be in healthy condition.")
                                    st.markdown("""
                                    **Maintenance Tips for Continued Health:**
                                    - Continue regular monitoring for early disease detection
                                    - Maintain proper irrigation and drainage
                                    - Ensure adequate spacing between plants
                                    - Keep the field clean of plant debris
                                    - Practice crop rotation to prevent soil-borne diseases
                                    """)
                            
                            # Treatment duration
                            duration = result.get('duration', '7-14 days')
                            st.markdown(f"**Expected Recovery Time:** {duration}")
                            
                            # Next Steps
                            st.markdown("---")
                            st.subheader("📌 Next Steps")
                            next_steps = [
                                "1. **Identify severity:** Check multiple plants to understand disease spread.",
                                "2. **Isolate if needed:** Separate affected plants to prevent transmission.",
                                "3. **Choose treatment:** Prefer organic methods first; use chemicals only if organic fails.",
                                "4. **Monitor closely:** Check daily for 7-14 days to track effectiveness.",
                                "5. **Document results:** Keep records of treatment and outcomes for future reference."
                            ]
                            for step in next_steps:
                                st.markdown(step)
                            
                            # Download report
                            st.markdown("---")
                            report_lines = [
                                "=" * 60,
                                "CROP DISEASE DIAGNOSIS REPORT",
                                "=" * 60,
                                f"Image analyzed: {uploaded_file.name}",
                                f"Crop type: {crop_name}",
                                f"Severity Assessment: {severity}",
                                "",
                                f"DETECTION RESULTS:",
                                f"Disease: {disease}",
                                f"Confidence: {confidence:.1%}",
                                "",
                                f"DESCRIPTION:",
                                description,
                                "",
                            ]
                            
                            if symptoms:
                                report_lines.append("SYMPTOMS:")
                                for symptom in symptoms:
                                    report_lines.append(f"- {symptom}")
                                report_lines.append("")
                            
                            if org:
                                report_lines.append("ORGANIC REMEDIES:")
                                for remedy in org:
                                    report_lines.append(f"- {remedy}")
                                report_lines.append("")
                            
                            if chem:
                                report_lines.append("CHEMICAL SOLUTIONS:")
                                for solution in chem:
                                    report_lines.append(f"- {solution}")
                                report_lines.append("")
                            
                            report_lines.append(f"PREVENTION: {prevention}")
                            report_lines.append(f"TREATMENT COST: {cost}")
                            report_lines.append(f"RECOVERY TIME: {duration}")
                            report_lines.append("=" * 60)
                            
                            report_text = "\n".join(report_lines)
                            
                            st.download_button(
                                label="📥 Download Diagnosis Report (TXT)",
                                data=report_text.encode('utf-8'),
                                file_name=f"disease_diagnosis_{uploaded_file.name.split('.')[0]}.txt",
                                mime="text/plain",
                                width="stretch"
                            )
                            
                            # Additional help
                            with st.expander("💡 How accurate is this diagnosis?"):
                                st.markdown("""
                                **Image Analysis Accuracy:**
                                - This AI system analyzes color patterns and visual features in crop images
                                - Confidence scores indicate how certain the system is about the diagnosis
                                - For best results, take clear, well-lit photos of affected leaf areas
                                - If results are unclear, consult a local agricultural expert or extension officer
                                
                                **Tips for better diagnosis:**
                                - Capture clear images with good lighting
                                - Focus on affected areas (diseased leaves/stems)
                                - Include both healthy and diseased parts for comparison
                                - Multiple images from different angles help confirm diagnosis
                                """)
                            
                            with st.expander("🌾 When to contact an expert"):
                                st.markdown("""
                                Contact a local agricultural extension officer or expert if:
                                - You're unsure about the diagnosis
                                - The recommended treatments don't show improvement after 7 days
                                - Multiple diseases appear to be present simultaneously
                                - Confidence score is low (below 60%)
                                - The disease is spreading rapidly despite treatment
                                """)
                except requests.exceptions.RequestException as e:
                    st.error(f"❌ Analysis failed: Could not connect to the analysis service.")
        else:
            # Show helpful information when no image is uploaded
            st.info("""
            📸 **How to use this feature:**
            1. **Take a photo** of your crop showing any visible symptoms
            2. **Upload the image** using the file uploader above
            3. **Select your crop type** for better accuracy
            4. **Assess severity** (if visible disease)
            5. **Click Analyze** to run the AI disease detection
            6. **Review results** with treatment options and next steps
            
            **Best practices for image quality:**
            - Use natural daylight for good visibility
            - Focus on affected areas (damaged leaves, discolored stems)
            - Capture both healthy and diseased parts if possible
            - Avoid blurry images
            - Include scale reference if taking very close photos
            """)
    
    with health_tabs[1]:  # Crop Health Status Tab
        st.subheader("📊 Overall Crop Health Status")
        st.markdown("Track and monitor your crop health over time")
        
        col1, col2 = st.columns(2)
        with col1:
            selected_crop = st.selectbox(
                "Select crop to check:",
                ["🍅 Tomato", "🍚 Rice", "🌾 Wheat", "🌻 Cotton"],
                key="health_status_crop"
            )
        with col2:
            health_level = st.slider(
                "Current Health Level:",
                min_value=0,
                max_value=100,
                value=80,
                step=5
            )
        
        # Health metrics
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Plant Vigor", f"{health_level}%", "Good" if health_level > 70 else "Fair")
        with col2:
            st.metric("Disease Risk", f"{100-health_level}%", "Low" if health_level > 70 else "High")
        with col3:
            st.metric("Leaf Color", "Green" if health_level > 60 else "Yellow", "✓" if health_level > 60 else "⚠️")
        with col4:
            st.metric("Growth Rate", "Normal" if health_level > 70 else "Slow", "↑" if health_level > 70 else "↓")
        
        st.markdown("---")
        st.markdown("**Health Monitoring Tips:**")
        st.markdown("""
        - 🌱 **Regular Inspection**: Check plants 2-3 times per week
        - 💧 **Proper Watering**: Water at soil level to prevent fungal issues
        - 🌞 **Sunlight**: Ensure adequate light exposure
        - 🌬️ **Air Circulation**: Maintain proper spacing between plants
        - 📊 **Record Keeping**: Document observations for trend analysis
        """)
    
    with health_tabs[2]:  # Disease Guide Tab
        st.subheader("ℹ️ Crop Disease Reference Guide")
        st.markdown("Quick reference for common diseases in your crops")
        
        guide_crop = st.selectbox(
            "Select a crop to view diseases:",
            ["🍅 Tomato", "🍚 Rice", "🌾 Wheat", "🌻 Cotton"],
            key="disease_guide_crop"
        )
        
        # Create disease list for selected crop
        diseases_info = {
            "🍅 Tomato": [
                ("Late Blight", "Brown spots with concentric rings, white mold on undersides"),
                ("Early Blight", "Dark brown spots with target rings, affects lower leaves first"),
                ("Powdery Mildew", "White powdery coating on leaves, distorted growth"),
                ("Septoria Leaf Spot", "Circular spots with gray centers and dark borders")
            ],
            "🍚 Rice": [
                ("Blast Disease", "Diamond-shaped lesions, affects panicles"),
                ("Brown Spot", "Small brown circular spots with dark margins"),
                ("Leaf Scald", "White lesions with brown margins from leaf tips")
            ],
            "🌾 Wheat": [
                ("Leaf Rust", "Reddish-orange pustules on leaves"),
                ("Stem Rust", "Orange pustules on stems and leaf sheaths"),
                ("Powdery Mildew", "White powdery coating, primarily on upper leaves")
            ],
            "🌻 Cotton": [
                ("Leaf Spot", "Brown to gray spots, concentric rings"),
                ("Verticillium Wilt", "One-sided yellowing, wilting, vascular browning"),
                ("Anthracnose", "Circular lesions with dark margins, affects bolls")
            ]
        }
        
        if guide_crop in diseases_info:
            for disease_name, description in diseases_info[guide_crop]:
                with st.expander(f"🔍 {disease_name}"):
                    st.markdown(f"**Description:** {description}")
                    st.markdown("""
                    **What to Do:**
                    1. Remove infected plant parts immediately
                    2. Improve air circulation
                    3. Try organic remedies first
                    4. Use chemicals only if organic fails
                    5. Monitor daily for 7-14 days
                    """)
                    st.markdown("Upload an image above to get specific diagnosis and treatment recommendations!")



# --- Tab 4: Govt Schemes ---
with tab4:
    st.header(t.get("tab_schemes", "📜 Govt. Schemes"))
    st.markdown("Find government schemes you're eligible for based on your profile.")
    
    col1, col2 = st.columns(2)
    with col1:
        gs_state = st.text_input("State:", "Rajasthan", key="gs_state")
    with col2:
        gs_gender = st.selectbox("Farmer Gender:", ["Any", "Male", "Female"], index=0)
    
    col3, col4 = st.columns(2)
    with col3:
        gs_land = st.number_input("Land holding (acres):", min_value=0.0, value=1.0, step=0.1)
    with col4:
        gs_loanee = st.checkbox("Is loanee?", value=False)
    
    if st.button("Find Eligible Schemes", key="get_schemes", type="primary"):
        try:
            with st.spinner("Fetching government schemes from live sources..."):
                profile = {
                    "gender": None if gs_gender == "Any" else gs_gender,
                    "land_holding_acres": float(gs_land) if gs_land > 0 else None,
                    "is_loanee": bool(gs_loanee)
                }
                resp = requests.post(f"{BACKEND_URL}/api/v1/govt_schemes", json=profile, params={"state": gs_state, "lang": selected_language_code}, timeout=30)
                resp.raise_for_status()
                data = resp.json()

                if data.get("message"):
                    st.success(data.get("message"))
                
                schemes = data.get("eligible_schemes", [])
                
                if schemes:
                    st.subheader(f"📋 {len(schemes)} Schemes Found")
                    
                    for idx, s in enumerate(schemes, 1):
                        with st.container(border=True):
                            # Scheme title with number
                            st.markdown(f"### {idx}. {s.get('title', 'Untitled')}")
                            
                            # Source badge
                            source = s.get('source', 'Government Database')
                            st.caption(f"📍 Source: {source}")
                            
                            # Description
                            if s.get('description'):
                                st.write(s.get('description'))
                            
                            # Benefits section
                            if s.get('benefits'):
                                st.markdown("**💰 Benefits:**")
                                st.write(s.get('benefits'))
                            
                            # Eligibility criteria
                            criteria = s.get('eligibility_criteria', {})
                            if criteria and any(criteria.values()):
                                st.markdown("**✅ Eligibility Criteria:**")
                                for k, v in criteria.items():
                                    if v:
                                        # Format key name
                                        key_display = k.replace("_", " ").title()
                                        st.write(f"- **{key_display}:** {v}")
                            
                            # Application link
                            link = s.get('url') or s.get('link')
                            if link:
                                st.markdown(f"🔗 [Apply Now / Learn More]({link})")
                else:
                    st.info("No schemes found matching your criteria. Try adjusting your profile details.")

        except requests.exceptions.RequestException as e:
            st.error(f"Could not fetch government schemes: {e}")

# --- Tab 5: Crop Recommendations ---
with tab5:
    st.header(t.get("tab_recommendations", "🌍 Crop Recommendations"))
    st.markdown("Get personalized crop recommendations based on your location's agro-climatic zone.")
    
    col1, col2 = st.columns(2)
    with col1:
        rec_city = st.text_input("City / District:", "Udaipur", key="rec_city", placeholder="Enter your city or district")
    with col2:
        rec_state = st.text_input("State:", "Rajasthan", key="rec_state", placeholder="Enter your state")
    
    if st.button("Get Recommendations", key="get_recs", type="primary"):
        try:
            with st.spinner("🔍 Fetching crop recommendations for your location..."):
                resp = requests.get(f"{BACKEND_URL}/api/v1/crop_recommendation", params={"city": rec_city, "state": rec_state}, timeout=20)
                resp.raise_for_status()
                result = resp.json()

                location = result.get("location", {})
                
                # Display location information
                with st.container(border=True):
                    st.subheader("📍 Your Location Details")
                    col_a, col_b, col_c = st.columns(3)
                    with col_a:
                        st.metric("City/District", location.get("city", "N/A"))
                    with col_b:
                        st.metric("State", location.get("state", "N/A"))
                    with col_c:
                        zone_name = location.get("agro_climatic_zone") or location.get("agro_climatic_zone_name", "N/A")
                        st.metric("Zone Type", zone_name.split("(")[0].strip() if zone_name != "N/A" else "N/A")
                    
                    st.markdown(f"**Full Zone Name:** {zone_name}")

                recs = result.get("recommended_crops", [])
                if recs and recs[0] != "General crop recommendations not available for this area.":
                    st.subheader(f"🌾 Recommended Crops ({len(recs)} options)")
                    
                    # Display recommended crops in responsive columns (3 per row)
                    cols_per_row = 3
                    for i in range(0, len(recs), cols_per_row):
                        row = recs[i:i+cols_per_row]
                        cols = st.columns(len(row))
                        for col, crop_name in zip(cols, row):
                            with col:
                                st.markdown(
                                    f"""
                                    <div style='background-color: #f0f8f0; border-left: 4px solid #0b6623; padding: 15px; border-radius: 5px;'>
                                        <p style='color: #111827; font-size: 18px; font-weight: bold; margin: 0;'>{crop_name}</p>
                                        <p style='color: #0b6623; font-size: 12px; margin: 5px 0 0 0;'>✓ Suitable for your zone</p>
                                    </div>
                                    """,
                                    unsafe_allow_html=True
                                )
                    
                    # Add tips section
                    st.markdown("---")
                    with st.expander("💡 Tips for Growing These Crops"):
                        st.markdown("""
                        - **Check soil conditions**: Use Soil Health Card Scheme for free soil testing
                        - **Water management**: Choose crops based on rainfall patterns in your region
                        - **Season timing**: Plant during appropriate Kharif (monsoon) or Rabi (winter) season
                        - **Local support**: Contact your agricultural extension office for region-specific guidance
                        - **Market demand**: Check mandi prices for crops with good returns in your area
                        """)
                else:
                    st.info("Crop recommendations not available for this specific location. Try entering a different city or state.")
                    st.info("No recommendations available for this location.")

        except requests.exceptions.RequestException as e:
            st.error(f"Could not fetch recommendations: {e}")