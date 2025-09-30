# Multilingual Translation System for Krishi Sakhi
import streamlit as st

class Translator:
    def __init__(self):
        self.translations = {
            "en": {
                # App Title and Headers
                "app_title": "🌾 Krishi Sakhi - Your Smart Farming Assistant",
                "dashboard": "Dashboard",
                "welcome_message": "Welcome back, {}! 🌾",
                "chatbot": "AI Assistant", 
                "crop_analyzer": "Crop Disease Analyzer",
                "activity_log": "Activity Logger",
                "weather": "Weather Forecast",
                "schemes": "Government Schemes",
                "settings": "Profile Settings",
                
                # Navigation
                "quick_actions": "⚡ Quick Actions",
                "recent_activities": "📅 Recent Activities",
                "recent_alerts": "🔔 Recent Alerts",
                "weather_summary": "🌤️ Weather Summary",
                
                # Crop Analyzer
                "upload_crop_image": "📸 Upload Crop Image",
                "choose_image": "Choose a crop image...",
                "analyze_button": "🔬 Analyze Crop Image",
                "analysis_results": "📋 Analysis Results",
                "treatment_options": "🏥 Treatment Options",
                "prevention_measures": "🛡️ Prevention Measures",
                "organic_solutions": "🌿 Organic Solutions",
                "tips_title": "📋 Tips for Best Results:",
                "tips_text": """
                • **Clear, well-lit images**
                • **Focus on affected areas**
                • **Avoid blurry photos**
                • **Show leaves/stems clearly**
                • **Natural lighting preferred**
                """,
                
                # Disease Names
                "healthy": "Healthy",
                "bacterial_blight": "Bacterial Blight",
                "leaf_spot": "Leaf Spot",
                "powdery_mildew": "Powdery Mildew",
                "rust": "Rust",
                "nutrient_deficiency": "Nutrient Deficiency",
                "pest_damage": "Pest Damage",
                
                # Common UI Elements
                "confidence": "Confidence",
                "severity": "Severity",
                "date": "Date",
                "save": "Save",
                "cancel": "Cancel",
                "edit": "Edit",
                "delete": "Delete",
                "view_all": "View All",
                "refresh": "Refresh",
                "loading": "Loading...",
                "success": "Success",
                "error": "Error",
                "warning": "Warning",
                "info": "Information",
                
                # Profile Settings
                "edit_profile": "📝 Edit Profile",
                "full_name": "Full Name",
                "phone": "Phone",
                "email": "Email",
                "location": "Location",
                "farm_size": "Farm Size (acres)",
                "preferred_language": "Preferred Language",
                "main_crops": "Main Crops",
                "update_profile": "💾 Update Profile",
                "profile_updated": "✅ Profile updated successfully!",
                
                # Weather
                "temperature": "Temperature",
                "humidity": "Humidity",
                "wind_speed": "Wind Speed",
                "weather_unavailable": "Weather data temporarily unavailable",
                
                # Activity Log
                "log_activity": "Log Activity",
                "activity_type": "Activity Type",
                "description": "Description",
                "cost": "Cost",
                "add_activity": "Add Activity",
                
                # Government Schemes
                "available_schemes": "🏛️ Available Schemes",
                "search_schemes": "Search schemes",
                "filter_by_state": "Filter by State (optional)",
                "eligibility": "Eligibility",
                "benefit": "Benefit",
                "how_to_apply": "How to Apply",
                
                # Messages
                "no_activities": "No Activities Yet",
                "no_schemes": "No schemes match your filters",
                "analysis_failed": "❌ Failed to analyze image. Please try again.",
                "model_loaded": "✅ Disease detection model loaded successfully!",
                "using_local_analysis": "💡 Using intelligent rule-based crop analysis",
                
                # Chatbot specific
                "chat_with_ai": "💬 Chat with AI Assistant",
                "type_message": "Type your farming question here...",
                "send_message": "Send",
                "voice_input": "🎤 Voice Input",
                "listening": "🎤 Listening...",
                "processing": "Processing...",
                "chat_history": "Chat History",
                "clear_chat": "Clear Chat",
                "ask_question": "Ask a Question",
                "farming_advice": "Get expert farming advice",
                
                # Crop Analyzer specific
                "upload_image": "Upload Image",
                "drag_drop_image": "Drag and drop an image here, or click to browse",
                "analyzing_image": "Analyzing image...",
                "disease_detected": "Disease Detected",
                "no_disease_detected": "No Disease Detected",
                "crop_health_good": "Your crop appears healthy!",
                "recommended_actions": "Recommended Actions",
                "immediate_treatment": "Immediate Treatment",
                "long_term_prevention": "Long-term Prevention",
                
                # Weather specific
                "current_weather": "Current Weather",
                "weather_forecast": "Weather Forecast",
                "today": "Today",
                "tomorrow": "Tomorrow",
                "this_week": "This Week",
                "feels_like": "Feels like",
                "uv_index": "UV Index",
                "visibility": "Visibility",
                "pressure": "Pressure",
                
                # Activity Log specific
                "add_new_activity": "Add New Activity",
                "select_activity_type": "Select Activity Type",
                "select_crop": "Select Crop",
                "activity_description": "Activity Description",
                "activity_cost": "Cost (₹)",
                "save_activity": "Save Activity",
                "activity_saved": "Activity saved successfully!",
                "total_activities": "Total Activities",
                "total_cost": "Total Cost",
                "this_month": "This Month",
                "last_month": "Last Month",
                "view_activities": "View Activities",
                "analytics": "Analytics",
                "calendar": "Calendar",
            },
            
            "hi": {  # Hindi
                "app_title": "🌾 कृषि सखी - आपका स्मार्ट कृषि सहायक",
                "dashboard": "डैशबोर्ड",
                "welcome_message": "वापसी पर स्वागत, {}! 🌾",
                "chatbot": "AI सहायक",
                "crop_analyzer": "फसल रोग विश्लेषक",
                "activity_log": "गतिविधि लॉगर",
                "weather": "मौसम पूर्वानुमान",
                "schemes": "सरकारी योजनाएं",
                "settings": "प्रोफ़ाइल सेटिंग्स",
                
                "quick_actions": "⚡ त्वरित कार्य",
                "recent_activities": "📅 हाल की गतिविधियां",
                "recent_alerts": "🔔 हाल की अलर्ट",
                "weather_summary": "🌤️ मौसम सारांश",
                
                "upload_crop_image": "📸 फसल की तस्वीर अपलोड करें",
                "choose_image": "फसल की तस्वीर चुनें...",
                "analyze_button": "🔬 फसल की तस्वीर का विश्लेषण करें",
                "analysis_results": "📋 विश्लेषण परिणाम",
                "treatment_options": "🏥 उपचार विकल्प",
                "prevention_measures": "🛡️ रोकथाम के उपाय",
                "organic_solutions": "🌿 जैविक समाधान",
                "tips_title": "📋 सर्वोत्तम परिणामों के लिए सुझाव:",
                "tips_text": """
                • **स्पष्ट, अच्छी रोशनी वाली तस्वीरें**
                • **प्रभावित क्षेत्रों पर ध्यान दें**
                • **धुंधली तस्वीरों से बचें**
                • **पत्तियों/तनों को स्पष्ट रूप से दिखाएं**
                • **प्राकृतिक प्रकाश को प्राथमिकता दें**
                """,
                
                "healthy": "स्वस्थ",
                "bacterial_blight": "बैक्टीरियल ब्लाइट",
                "leaf_spot": "पत्ती धब्बा",
                "powdery_mildew": "चूर्णी फफूंदी",
                "rust": "रतुआ",
                "nutrient_deficiency": "पोषक तत्व की कमी",
                "pest_damage": "कीट क्षति",
                
                "confidence": "विश्वास",
                "severity": "गंभीरता",
                "date": "दिनांक",
                "save": "सहेजें",
                "cancel": "रद्द करें",
                "edit": "संपादित करें",
                "delete": "हटाएं",
                "view_all": "सभी देखें",
                "refresh": "रीफ्रेश",
                "loading": "लोड हो रहा है...",
                "success": "सफलता",
                "error": "त्रुटि",
                "warning": "चेतावनी",
                "info": "जानकारी",
                
                "edit_profile": "📝 प्रोफ़ाइल संपादित करें",
                "full_name": "पूरा नाम",
                "phone": "फोन",
                "email": "ईमेल",
                "location": "स्थान",
                "farm_size": "खेत का आकार (एकड़)",
                "preferred_language": "पसंदीदा भाषा",
                "main_crops": "मुख्य फसलें",
                "update_profile": "💾 प्रोफ़ाइल अपडेट करें",
                "profile_updated": "✅ प्रोफ़ाइल सफलतापूर्वक अपडेट हो गया!",
                
                "temperature": "तापमान",
                "humidity": "आर्द्रता",
                "wind_speed": "हवा की गति",
                "weather_unavailable": "मौसम डेटा अस्थायी रूप से अनुपलब्ध",
                
                "log_activity": "गतिविधि लॉग करें",
                "activity_type": "गतिविधि प्रकार",
                "description": "विवरण",
                "cost": "लागत",
                "add_activity": "गतिविधि जोड़ें",
                
                "available_schemes": "🏛️ उपलब्ध योजनाएं",
                "search_schemes": "योजनाएं खोजें",
                "filter_by_state": "राज्य के अनुसार फ़िल्टर करें (वैकल्पिक)",
                "eligibility": "पात्रता",
                "benefit": "लाभ",
                "how_to_apply": "आवेदन कैसे करें",
                
                "no_activities": "अभी तक कोई गतिविधि नहीं",
                "no_schemes": "कोई योजना आपके फ़िल्टर से मेल नहीं खाती",
                "analysis_failed": "❌ तस्वीर का विश्लेषण करने में विफल। कृपया पुनः प्रयास करें।",
                "model_loaded": "✅ रोग पहचान मॉडल सफलतापूर्वक लोड हो गया!",
                "using_local_analysis": "💡 बुद्धिमान नियम-आधारित फसल विश्लेषण का उपयोग कर रहे हैं",
                
                # Chatbot specific
                "chat_with_ai": "💬 AI सहायक के साथ चैट करें",
                "type_message": "यहाँ अपना कृषि प्रश्न टाइप करें...",
                "send_message": "भेजें",
                "voice_input": "🎤 आवाज़ इनपुट",
                "listening": "🎤 सुन रहा है...",
                "processing": "प्रसंस्करण...",
                "chat_history": "चैट इतिहास",
                "clear_chat": "चैट साफ़ करें",
                "ask_question": "प्रश्न पूछें",
                "farming_advice": "विशेषज्ञ कृषि सलाह प्राप्त करें",
                
                # Crop Analyzer specific
                "upload_image": "तस्वीर अपलोड करें",
                "drag_drop_image": "यहाँ तस्वीर खींचें और छोड़ें, या ब्राउज़ करने के लिए क्लिक करें",
                "analyzing_image": "तस्वीर का विश्लेषण कर रहे हैं...",
                "disease_detected": "रोग का पता चला",
                "no_disease_detected": "कोई रोग नहीं मिला",
                "crop_health_good": "आपकी फसल स्वस्थ दिखती है!",
                "recommended_actions": "सुझाए गए कार्य",
                "immediate_treatment": "तत्काल उपचार",
                "long_term_prevention": "दीर्घकालिक रोकथाम",
                
                # Weather specific
                "current_weather": "वर्तमान मौसम",
                "weather_forecast": "मौसम पूर्वानुमान",
                "today": "आज",
                "tomorrow": "कल",
                "this_week": "इस सप्ताह",
                "feels_like": "महसूस होता है",
                "uv_index": "UV सूचकांक",
                "visibility": "दृश्यता",
                "pressure": "दबाव",
                
                # Activity Log specific
                "add_new_activity": "नई गतिविधि जोड़ें",
                "select_activity_type": "गतिविधि प्रकार चुनें",
                "select_crop": "फसल चुनें",
                "activity_description": "गतिविधि विवरण",
                "activity_cost": "लागत (₹)",
                "save_activity": "गतिविधि सहेजें",
                "activity_saved": "गतिविधि सफलतापूर्वक सहेजी गई!",
                "total_activities": "कुल गतिविधियां",
                "total_cost": "कुल लागत",
                "this_month": "इस महीने",
                "last_month": "पिछले महीने",
                "view_activities": "गतिविधियां देखें",
                "analytics": "विश्लेषण",
                "calendar": "कैलेंडर",
            },
            
            "te": {  # Telugu
                "app_title": "🌾 కృషి సఖి - మీ స్మార్ట్ వ్యవసాయ సహాయకుడు",
                "dashboard": "డ్యాష్‌బోర్డ్",
                "welcome_message": "తిరిగి స్వాగతం, {}! 🌾",
                "chatbot": "AI సహాయకుడు",
                "crop_analyzer": "పంట వ్యాధి విశ్లేషకుడు",
                "activity_log": "కార్యకలాప లాగర్",
                "weather": "వాతావరణ అంచనా",
                "schemes": "ప్రభుత్వ పథకాలు",
                "settings": "ప్రొఫైల్ సెట్టింగ్స్",
                
                "quick_actions": "⚡ త్వరిత చర్యలు",
                "recent_activities": "📅 ఇటీవలి కార్యకలాపాలు",
                "recent_alerts": "🔔 ఇటీవలి హెచ్చరికలు",
                "weather_summary": "🌤️ వాతావరణ సారాంశం",
                
                "upload_crop_image": "📸 పంట చిత్రాన్ని అప్‌లోడ్ చేయండి",
                "choose_image": "పంట చిత్రాన్ని ఎంచుకోండి...",
                "analyze_button": "🔬 పంట చిత్రాన్ని విశ్లేషించండి",
                "analysis_results": "📋 విశ్లేషణ ఫలితాలు",
                "treatment_options": "🏥 చికిత్స ఎంపికలు",
                "prevention_measures": "🛡️ నివారణ చర్యలు",
                "organic_solutions": "🌿 సేంద్రీయ పరిష్కారాలు",
                "tips_title": "📋 ఉత్తమ ఫలితాల కోసం చిట్కాలు:",
                "tips_text": """
                • **స్పష్టమైన, బాగా వెలుతురు ఉన్న చిత్రాలు**
                • **ప్రభావిత ప్రాంతాలపై దృష్టి పెట్టండి**
                • **అస్పష్ట ఫోటోలను నివారించండి**
                • **ఆకులు/కాండాలను స్పష్టంగా చూపించండి**
                • **సహజ వెలుతురుకు ప్రాధాన్యత ఇవ్వండి**
                """,
                
                "healthy": "ఆరోగ్యకరమైన",
                "bacterial_blight": "బ్యాక్టీరియల్ బ్లైట్",
                "leaf_spot": "ఆకు మచ్చ",
                "powdery_mildew": "పొడి బూజు",
                "rust": "తుప్పు",
                "nutrient_deficiency": "పోషక లోపం",
                "pest_damage": "కీటకాల నష్టం",
                
                "confidence": "విశ్వాసం",
                "severity": "తీవ్రత",
                "date": "తేదీ",
                "save": "సేవ్ చేయండి",
                "cancel": "రద్దు చేయండి",
                "edit": "సవరించండి",
                "delete": "తొలగించండి",
                "view_all": "అన్నీ చూడండి",
                "refresh": "రిఫ్రెష్",
                "loading": "లోడ్ అవుతోంది...",
                "success": "విజయం",
                "error": "లోపం",
                "warning": "హెచ్చరిక",
                "info": "సమాచారం",
                
                "edit_profile": "📝 ప్రొఫైల్‌ను సవరించండి",
                "full_name": "పూర్తి పేరు",
                "phone": "ఫోన్",
                "email": "ఇమెయిల్",
                "location": "స్థానం",
                "farm_size": "వ్యవసాయ భూమి పరిమాణం (ఎకరాలు)",
                "preferred_language": "ప్రాధాన్య భాష",
                "main_crops": "ప్రధాన పంటలు",
                "update_profile": "💾 ప్రొఫైల్‌ను అప్‌డేట్ చేయండి",
                "profile_updated": "✅ ప్రొఫైల్ విజయవంతంగా అప్‌డేట్ చేయబడింది!",
                
                "temperature": "ఉష్ణోగ్రత",
                "humidity": "తేమ",
                "wind_speed": "గాలి వేగం",
                "weather_unavailable": "వాతావరణ డేటా తాత్కాలికంగా అందుబాటులో లేదు",
                
                "log_activity": "కార్యకలాపాన్ని లాగ్ చేయండి",
                "activity_type": "కార్యకలాప రకం",
                "description": "వివరణ",
                "cost": "ఖర్చు",
                "add_activity": "కార్యకలాపాన్ని జోడించండి",
                
                "available_schemes": "🏛️ అందుబాటులో ఉన్న పథకాలు",
                "search_schemes": "పథకాలను వెతకండి",
                "filter_by_state": "రాష్ట్రం ద్వారా ఫిల్టర్ చేయండి (ఐచ్ఛికం)",
                "eligibility": "అర్హత",
                "benefit": "ప్రయోజనం",
                "how_to_apply": "ఎలా దరఖాస్తు చేయాలి",
                
                "no_activities": "ఇంకా కార్యకలాపాలు లేవు",
                "no_schemes": "మీ ఫిల్టర్‌లకు సరిపోలే పథకాలు లేవు",
                "analysis_failed": "❌ చిత్రాన్ని విశ్లేషించడంలో విఫలమైంది. దయచేసి మళ్లీ ప్రయత్నించండి.",
                "model_loaded": "✅ వ్యాధి గుర్తింపు మోడల్ విజయవంతంగా లోడ్ చేయబడింది!",
                "using_local_analysis": "💡 తెలివైన నియమ-ఆధారిత పంట విశ్లేషణను ఉపయోగిస్తున్నాము",
                
                # Chatbot specific
                "chat_with_ai": "💬 AI సహాయకుడితో చాట్ చేయండి",
                "type_message": "ఇక్కడ మీ వ్యవసాయ ప్రశ్నను టైప్ చేయండి...",
                "send_message": "పంపండి",
                "voice_input": "🎤 వాయిస్ ఇన్‌పుట్",
                "listening": "🎤 వింటోంది...",
                "processing": "ప్రాసెసింగ్...",
                "chat_history": "చాట్ చరిత్ర",
                "clear_chat": "చాట్ క్లియర్ చేయండి",
                "ask_question": "ప్రశ్న అడగండి",
                "farming_advice": "నిపుణుల వ్యవసాయ సలహా పొందండి",
                
                # Crop Analyzer specific
                "upload_image": "చిత్రం అప్‌లోడ్ చేయండి",
                "drag_drop_image": "ఇక్కడ చిత్రాన్ని లాగి వదలండి, లేదా బ్రౌజ్ చేయడానికి క్లిక్ చేయండి",
                "analyzing_image": "చిత్రాన్ని విశ్లేషిస్తోంది...",
                "disease_detected": "వ్యాధి గుర్తించబడింది",
                "no_disease_detected": "వ్యాధి గుర్తించబడలేదు",
                "crop_health_good": "మీ పంట ఆరోగ్యంగా కనిపిస్తోంది!",
                "recommended_actions": "సిఫార్సు చేయబడిన చర్యలు",
                "immediate_treatment": "తక్షణ చికిత్స",
                "long_term_prevention": "దీర్ఘకాలిక నివారణ",
                
                # Weather specific
                "current_weather": "ప్రస్తుత వాతావరణం",
                "weather_forecast": "వాతావరణ అంచనా",
                "today": "ఈరోజు",
                "tomorrow": "రేపు",
                "this_week": "ఈ వారం",
                "feels_like": "అనిపిస్తుంది",
                "uv_index": "UV సూచిక",
                "visibility": "దృశ్యత",
                "pressure": "ఒత్తిడి",
                
                # Activity Log specific
                "add_new_activity": "కొత్త కార్యకలాపం జోడించండి",
                "select_activity_type": "కార్యకలాప రకాన్ని ఎంచుకోండి",
                "select_crop": "పంటను ఎంచుకోండి",
                "activity_description": "కార్యకలాప వివరణ",
                "activity_cost": "ఖర్చు (₹)",
                "save_activity": "కార్యకలాపాన్ని సేవ్ చేయండి",
                "activity_saved": "కార్యకలాపం విజయవంతంగా సేవ్ చేయబడింది!",
                "total_activities": "మొత్తం కార్యకలాపాలు",
                "total_cost": "మొత్తం ఖర్చు",
                "this_month": "ఈ నెల",
                "last_month": "గత నెల",
                "view_activities": "కార్యకలాపాలు చూడండి",
                "analytics": "విశ్లేషణలు",
                "calendar": "క్యాలెండర్",
            },
            
            "ml": {  # Malayalam
                "app_title": "🌾 കൃഷി സഖി - നിങ്ങളുടെ സ്മാർട്ട് കാർഷിക സഹായി",
                "dashboard": "ഡാഷ്‌ബോർഡ്",
                "welcome_message": "തിരിച്ചുവരവിൽ സ്വാഗതം, {}! 🌾",
                "chatbot": "AI സഹായി",
                "crop_analyzer": "വിള രോഗ വിശകലനം",
                "activity_log": "പ്രവർത്തന ലോഗർ",
                "weather": "കാലാവസ്ഥാ പ്രവചനം",
                "schemes": "സർക്കാർ പദ്ധതികൾ",
                "settings": "പ്രൊഫൈൽ ക്രമീകരണങ്ങൾ",
                
                "quick_actions": "⚡ ദ്രുത പ്രവർത്തനങ്ങൾ",
                "recent_activities": "📅 സമീപകാല പ്രവർത്തനങ്ങൾ",
                "recent_alerts": "🔔 സമീപകാല മുന്നറിയിപ്പുകൾ",
                "weather_summary": "🌤️ കാലാവസ്ഥാ സംഗ്രഹം",
                
                "upload_crop_image": "📸 വിള ചിത്രം അപ്‌ലോഡ് ചെയ്യുക",
                "choose_image": "വിള ചിത്രം തിരഞ്ഞെടുക്കുക...",
                "analyze_button": "🔬 വിള ചിത്രം വിശകലനം ചെയ്യുക",
                "analysis_results": "📋 വിശകലന ഫലങ്ങൾ",
                "treatment_options": "🏥 ചികിത്സാ ഓപ്ഷനുകൾ",
                "prevention_measures": "🛡️ പ്രതിരോധ നടപടികൾ",
                "organic_solutions": "🌿 ജൈവിക പരിഹാരങ്ങൾ",
                "tips_title": "📋 മികച്ച ഫലങ്ങൾക്കുള്ള നുറുങ്ങുകൾ:",
                "tips_text": """
                • **വ്യക്തമായ, നല്ല വെളിച്ചമുള്ള ചിത്രങ്ങൾ**
                • **ബാധിത പ്രദേശങ്ങളിൽ ശ്രദ്ധ കേന്ദ്രീകരിക്കുക**
                • **മങ്ങിയ ഫോട്ടോകൾ ഒഴിവാക്കുക**
                • **ഇലകൾ/തണ്ടുകൾ വ്യക്തമായി കാണിക്കുക**
                • **പ്രകൃതിദത്ത വെളിച്ചത്തിന് മുൻഗണന നൽകുക**
                """,
                
                "healthy": "ആരോഗ്യകരം",
                "bacterial_blight": "ബാക്ടീരിയൽ ബ്ലൈറ്റ്",
                "leaf_spot": "ഇല പുള്ളി",
                "powdery_mildew": "പൊടി പൂപ്പൽ",
                "rust": "തുരുമ്പ്",
                "nutrient_deficiency": "പോഷക കുറവ്",
                "pest_damage": "കീട നാശം",
                
                "confidence": "വിശ്വാസം",
                "severity": "തീവ്രത",
                "date": "തീയതി",
                "save": "സംരക്ഷിക്കുക",
                "cancel": "റദ്ദാക്കുക",
                "edit": "എഡിറ്റ് ചെയ്യുക",
                "delete": "ഇല്ലാതാക്കുക",
                "view_all": "എല്ലാം കാണുക",
                "refresh": "പുതുക്കുക",
                "loading": "ലോഡിംഗ്...",
                "success": "വിജയം",
                "error": "പിശക്",
                "warning": "മുന്നറിയിപ്പ്",
                "info": "വിവരങ്ങൾ",
                
                "edit_profile": "📝 പ്രൊഫൈൽ എഡിറ്റ് ചെയ്യുക",
                "full_name": "പൂർണ്ണ നാമം",
                "phone": "ഫോൺ",
                "email": "ഇമെയിൽ",
                "location": "സ്ഥലം",
                "farm_size": "കൃഷിയിടത്തിന്റെ വലുപ്പം (ഏക്കർ)",
                "preferred_language": "ഇഷ്ട ഭാഷ",
                "main_crops": "പ്രധാന വിളകൾ",
                "update_profile": "💾 പ്രൊഫൈൽ അപ്‌ഡേറ്റ് ചെയ്യുക",
                "profile_updated": "✅ പ്രൊഫൈൽ വിജയകരമായി അപ്‌ഡേറ്റ് ചെയ്തു!",
                
                "temperature": "താപനില",
                "humidity": "ആർദ്രത",
                "wind_speed": "കാറ്റിന്റെ വേഗത",
                "weather_unavailable": "കാലാവസ്ഥാ ഡാറ്റ താത്കാലികമായി ലഭ്യമല്ല",
                
                "log_activity": "പ്രവർത്തനം ലോഗ് ചെയ്യുക",
                "activity_type": "പ്രവർത്തന തരം",
                "description": "വിവരണം",
                "cost": "ചെലവ്",
                "add_activity": "പ്രവർത്തനം ചേർക്കുക",
                
                "available_schemes": "🏛️ ലഭ്യമായ പദ്ധതികൾ",
                "search_schemes": "പദ്ധതികൾ തിരയുക",
                "filter_by_state": "സംസ്ഥാനം അനുസരിച്ച് ഫിൽട്ടർ ചെയ്യുക (ഓപ്ഷണൽ)",
                "eligibility": "യോഗ്യത",
                "benefit": "ആനുകൂല്യം",
                "how_to_apply": "എങ്ങനെ അപേക്ഷിക്കാം",
                
                "no_activities": "ഇതുവരെ പ്രവർത്തനങ്ങളൊന്നുമില്ല",
                "no_schemes": "നിങ്ങളുടെ ഫിൽട്ടറുകളുമായി പൊരുത്തപ്പെടുന്ന പദ്ധതികളൊന്നുമില്ല",
                "analysis_failed": "❌ ചിത്രം വിശകലനം ചെയ്യുന്നതിൽ പരാജയപ്പെട്ടു. ദയവായി വീണ്ടും ശ്രമിക്കുക.",
                "model_loaded": "✅ രോഗ തിരിച്ചറിയൽ മോഡൽ വിജയകരമായി ലോഡ് ചെയ്തു!",
                "using_local_analysis": "💡 ബുദ്ധിപരമായ നിയമാധിഷ്ഠിത വിള വിശകലനം ഉപയോഗിക്കുന്നു",
                
                # Chatbot specific
                "chat_with_ai": "💬 AI സഹായിയുമായി ചാറ്റ് ചെയ്യുക",
                "type_message": "ഇവിടെ നിങ്ങളുടെ കാർഷിക ചോദ്യം ടൈപ്പ് ചെയ്യുക...",
                "send_message": "അയയ്ക്കുക",
                "voice_input": "🎤 വോയ്സ് ഇൻപുട്ട്",
                "listening": "🎤 കേൾക്കുന്നു...",
                "processing": "പ്രോസസ്സിംഗ്...",
                "chat_history": "ചാറ്റ് ചരിത്രം",
                "clear_chat": "ചാറ്റ് ക്ലിയർ ചെയ്യുക",
                "ask_question": "ചോദ്യം ചോദിക്കുക",
                "farming_advice": "വിദഗ്ധ കാർഷിക ഉപദേശം നേടുക",
                
                # Crop Analyzer specific
                "upload_image": "ചിത്രം അപ്‌ലോഡ് ചെയ്യുക",
                "drag_drop_image": "ഇവിടെ ചിത്രം വലിച്ചിട്ടു വിടുക, അല്ലെങ്കിൽ ബ്രൗസ് ചെയ്യാൻ ക്ലിക്ക് ചെയ്യുക",
                "analyzing_image": "ചിത്രം വിശകലനം ചെയ്യുന്നു...",
                "disease_detected": "രോഗം കണ്ടെത്തി",
                "no_disease_detected": "രോഗം കണ്ടെത്തിയില്ല",
                "crop_health_good": "നിങ്ങളുടെ വിള ആരോഗ്യകരമായി കാണപ്പെടുന്നു!",
                "recommended_actions": "ശുപാർശ ചെയ്യുന്ന പ്രവർത്തനങ്ങൾ",
                "immediate_treatment": "ഉടനടി ചികിത്സ",
                "long_term_prevention": "ദീർഘകാല പ്രതിരോധം",
                
                # Weather specific
                "current_weather": "നിലവിലെ കാലാവസ്ഥ",
                "weather_forecast": "കാലാവസ്ഥാ പ്രവചനം",
                "today": "ഇന്ന്",
                "tomorrow": "നാളെ",
                "this_week": "ഈ ആഴ്ച",
                "feels_like": "അനുഭവപ്പെടുന്നത്",
                "uv_index": "UV സൂചിക",
                "visibility": "ദൃശ്യത",
                "pressure": "മർദ്ദം",
                
                # Activity Log specific
                "add_new_activity": "പുതിയ പ്രവർത്തനം ചേർക്കുക",
                "select_activity_type": "പ്രവർത്തന തരം തിരഞ്ഞെടുക്കുക",
                "select_crop": "വിള തിരഞ്ഞെടുക്കുക",
                "activity_description": "പ്രവർത്തന വിവരണം",
                "activity_cost": "ചെലവ് (₹)",
                "save_activity": "പ്രവർത്തനം സംരക്ഷിക്കുക",
                "activity_saved": "പ്രവർത്തനം വിജയകരമായി സംരക്ഷിച്ചു!",
                "total_activities": "മൊത്തം പ്രവർത്തനങ്ങൾ",
                "total_cost": "മൊത്തം ചെലവ്",
                "this_month": "ഈ മാസം",
                "last_month": "കഴിഞ്ഞ മാസം",
                "view_activities": "പ്രവർത്തനങ്ങൾ കാണുക",
                "analytics": "വിശകലനം",
                "calendar": "കലണ്ടർ",
            }
        }
        
        # Set default language
        if 'selected_language' not in st.session_state:
            st.session_state.selected_language = 'en'
    
    def get_text(self, key: str, lang: str = None) -> str:
        """Get translated text for a given key"""
        if lang is None:
            lang = st.session_state.get('selected_language', 'en')
        
        return self.translations.get(lang, {}).get(key, 
               self.translations.get('en', {}).get(key, key))
    
    def language_selector(self):
        """Show language selector in sidebar"""
        languages = {
            'en': '🇺🇸 English',
            'hi': '🇮🇳 हिंदी',
            'te': '🇮🇳 తెలుగు',
            'ml': '🇮🇳 മലയാളം'
        }
        
        current_lang = st.session_state.get('selected_language', 'en')
        
        # Create a more prominent language selector
        st.markdown("### 🌐 Language")
        selected = st.radio(
            "Select Language:",
            options=list(languages.keys()),
            format_func=lambda x: languages[x],
            index=list(languages.keys()).index(current_lang),
            key="language_selector",
            horizontal=False
        )
        
        if selected != current_lang:
            st.session_state.selected_language = selected
            # Force rerun to update all translations
            st.rerun()
        
        return selected

# Global translator instance
translator = Translator()
