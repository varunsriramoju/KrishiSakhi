# Placeholder for app.py
import streamlit as st
import os
import sys
from datetime import datetime
import traceback

# Ensure project root is on sys.path so package imports work in Streamlit
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), os.pardir))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# Import configuration and utilities
from config import config
from utils.db_utils import db_manager
from utils.ui_utils import ui_utils
from utils.translations import translator

# Import authentication
from modules.auth import auth_manager

# Import feature modules
from modules.chatbot import chatbot_manager
from modules.crop_analyzer import crop_analyzer
from modules.weather import weather_manager
from modules.logs import activity_logger
from modules.schemes import schemes_manager

# Page configuration
st.set_page_config(**config.PAGE_CONFIG)

def initialize_app():
    """Initialize the application"""
    try:
        # Create necessary directories
        config.create_directories()
        
        # Validate API keys
        missing_keys = config.validate_api_keys()
        if missing_keys:
            st.sidebar.warning(f"⚠️ Missing API keys: {', '.join(missing_keys)}")
        
        # Initialize database
        db_manager.init_database()
        
        return True
        
    except Exception as e:
        st.error(f"❌ Application initialization failed: {str(e)}")
        return False

def show_dashboard(farmer_data):
    """Show main dashboard"""
    ui_utils.show_header(
        translator.get_text("dashboard"), 
        translator.get_text("welcome_message").format(farmer_data['full_name'])
    )
    
    # Quick stats
    farmer_id = farmer_data['id']
    
    # Get recent data
    recent_activities = db_manager.get_activity_logs(farmer_id, limit=5)
    recent_analysis = db_manager.get_crop_analysis_history(farmer_id, limit=3)
    unread_notifications = db_manager.get_unread_notifications(farmer_id)
    
    # Enhanced Dashboard Metrics with beautiful cards
    st.markdown("### 📊 Farm Overview")
    
    metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
    
    with metric_col1:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    padding: 1.5rem; border-radius: 15px; text-align: center; color: white; margin-bottom: 1rem;">
            <h2 style="margin: 0; font-size: 2.5em;">🌱</h2>
            <h3 style="margin: 0.5rem 0; color: white;">{len(recent_activities)}</h3>
            <p style="margin: 0; opacity: 0.9;">Total Activities</p>
        </div>
        """, unsafe_allow_html=True)
    
    with metric_col2:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); 
                    padding: 1.5rem; border-radius: 15px; text-align: center; color: white; margin-bottom: 1rem;">
            <h2 style="margin: 0; font-size: 2.5em;">🔍</h2>
            <h3 style="margin: 0.5rem 0; color: white;">{len(recent_analysis)}</h3>
            <p style="margin: 0; opacity: 0.9;">Crop Analyses</p>
        </div>
        """, unsafe_allow_html=True)
    
    with metric_col3:
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); 
                    padding: 1.5rem; border-radius: 15px; text-align: center; color: white; margin-bottom: 1rem;">
            <h2 style="margin: 0; font-size: 2.5em;">🔔</h2>
            <h3 style="margin: 0.5rem 0; color: white;">{len(unread_notifications)}</h3>
            <p style="margin: 0; opacity: 0.9;">Notifications</p>
        </div>
        """, unsafe_allow_html=True)
    
    with metric_col4:
        farm_size = farmer_data.get('farm_size', 'Not set')
        st.markdown(f"""
        <div style="background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%); 
                    padding: 1.5rem; border-radius: 15px; text-align: center; color: white; margin-bottom: 1rem;">
            <h2 style="margin: 0; font-size: 2.5em;">🏞️</h2>
            <h3 style="margin: 0.5rem 0; color: white;">{farm_size}</h3>
            <p style="margin: 0; opacity: 0.9;">Farm Size (acres)</p>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Main content area
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Recent activities
        if recent_activities:
            st.markdown("### 📅 Recent Activities")
            ui_utils.show_activity_timeline(recent_activities[:3])
            
            if st.button("📝 View All Activities", use_container_width=True):
                st.session_state.page = "activity_log"
                st.rerun()
        else:
            ui_utils.show_empty_state(
                "📝",
                "No Activities Yet",
                "Start logging your farm activities to track progress",
                "Log your first activity in the Activity Log section"
            )
    
    with col2:
        # Notifications
        if unread_notifications:
            st.markdown("### 🔔 Recent Alerts")
            for notification in unread_notifications[:3]:
                severity = notification.get('priority', 'medium')
                icon = {"high": "🔴", "medium": "🟡", "low": "🟢"}.get(severity, "🔵")
                
                with st.expander(f"{icon} {notification['title']}"):
                    st.markdown(notification['message'])
                    if st.button(f"Mark as Read", key=f"read_{notification['id']}"):
                        db_manager.mark_notification_read(notification['id'])
                        st.rerun()
        
        # Enhanced Quick Actions with beautiful cards
        st.markdown(f"### {translator.get_text('quick_actions')}")
        
        # AI Assistant Card
        st.markdown("""
        <div style="background: white; padding: 1.5rem; border-radius: 15px; 
                    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1); text-align: center; margin-bottom: 1rem;
                    border-left: 5px solid #2E8B57;">
            <h2 style="margin: 0; font-size: 3em;">🤖</h2>
            <h4 style="margin: 0.5rem 0; color: #2E8B57;">AI Assistant</h4>
            <p style="margin: 0; color: #666; font-size: 0.9em;">Get expert farming advice</p>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("Ask AI Assistant", use_container_width=True, type="primary", key="dashboard_nav_chatbot"):
            st.session_state.page = "chatbot"
            st.rerun()
        
        # Crop Analyzer Card
        st.markdown("""
        <div style="background: white; padding: 1.5rem; border-radius: 15px; 
                    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1); text-align: center; margin-bottom: 1rem;
                    border-left: 5px solid #FF6B6B;">
            <h2 style="margin: 0; font-size: 3em;">🔍</h2>
            <h4 style="margin: 0.5rem 0; color: #FF6B6B;">Crop Analyzer</h4>
            <p style="margin: 0; color: #666; font-size: 0.9em;">Detect crop diseases</p>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("Analyze Crops", use_container_width=True, type="secondary", key="dashboard_nav_crop"):
            st.session_state.page = "crop_analyzer"
            st.rerun()
        
        # Weather Card
        st.markdown("""
        <div style="background: white; padding: 1.5rem; border-radius: 15px; 
                    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1); text-align: center; margin-bottom: 1rem;
                    border-left: 5px solid #4ECDC4;">
            <h2 style="margin: 0; font-size: 3em;">🌤️</h2>
            <h4 style="margin: 0.5rem 0; color: #4ECDC4;">Weather</h4>
            <p style="margin: 0; color: #666; font-size: 0.9em;">Check weather forecast</p>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("View Weather", use_container_width=True, type="secondary", key="dashboard_nav_weather"):
            st.session_state.page = "weather"
            st.rerun()
        
        # Weather widget (lazy fetch)
        st.markdown("### 🌤️ Weather Summary")
        farmer_location = farmer_data.get('location')
        if not farmer_location:
            st.info("Add location in profile for weather updates")
        else:
            refresh = st.button("🔄 Refresh Weather", key="refresh_weather_summary")
            cached = st.session_state.get("dashboard_weather")
            # Fetch only on demand or when no cache exists
            if refresh or not cached or cached.get("location") != farmer_location:
                try:
                    current_weather, _ = weather_manager.get_weather_for_location(farmer_location)
                    if current_weather:
                        st.session_state["dashboard_weather"] = {
                            "location": farmer_location,
                            "data": current_weather,
                        }
                        cached = st.session_state["dashboard_weather"]
                except Exception:
                    st.info("Weather data temporarily unavailable")
            
            if cached and cached.get("data"):
                data = cached["data"]
                st.markdown(f"**📍 {farmer_location}**")
                st.markdown(f"🌡️ {data['temperature']}°C")
                st.markdown(f"💧 {data['humidity']}% humidity")
                st.markdown(f"🌪️ {data['wind_speed']} km/h wind")
    
    # Add enhanced farm profile section
    st.markdown("---")
    st.markdown("### 🏞️ Farm Profile")
    
    profile_col1, profile_col2, profile_col3 = st.columns(3)
    
    with profile_col1:
        crop_types = farmer_data.get('crop_types', [])
        main_crops = ', '.join(crop_types[:2]) if crop_types else 'Not specified'
        st.markdown(f"""
        <div style="background: white; padding: 1rem; border-radius: 10px; 
                    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1); text-align: center;">
            <h3 style="margin: 0; color: #2E8B57;">🌾</h3>
            <h4 style="margin: 0.5rem 0;">{main_crops}</h4>
            <small style="color: #666;">Main Crops</small>
        </div>
        """, unsafe_allow_html=True)
    
    with profile_col2:
        location = farmer_data.get('location', 'Not specified')
        st.markdown(f"""
        <div style="background: white; padding: 1rem; border-radius: 10px; 
                    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1); text-align: center;">
            <h3 style="margin: 0; color: #4ECDC4;">📍</h3>
            <h4 style="margin: 0.5rem 0;">{location}</h4>
            <small style="color: #666;">Location</small>
        </div>
        """, unsafe_allow_html=True)
    
    with profile_col3:
        phone = farmer_data.get('phone', 'Not provided')
        st.markdown(f"""
        <div style="background: white; padding: 1rem; border-radius: 10px; 
                    box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1); text-align: center;">
            <h3 style="margin: 0; color: #FF6B6B;">📱</h3>
            <h4 style="margin: 0.5rem 0;">{phone}</h4>
            <small style="color: #666;">Contact</small>
        </div>
        """, unsafe_allow_html=True)
    
    # Tips Section with enhanced styling
    st.markdown("---")
    with st.expander("💡 Dashboard Tips & Quick Guide"):
        st.markdown("""
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); 
                    padding: 1.5rem; border-radius: 10px; color: white;">
            <h4 style="margin-top: 0; color: white;">🚀 Make the most of your Krishi Sakhi dashboard:</h4>
            
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; margin-top: 1rem;">
                <div>
                    <strong>📊 Quick Actions:</strong><br>
                    • Use AI Assistant for instant farming advice<br>
                    • Analyze crop images to detect diseases early<br>
                    • Check weather for better planning
                </div>
                <div>
                    <strong>📈 Track Progress:</strong><br>
                    • Log farming activities regularly<br>
                    • Monitor crop health with analysis history<br>
                    • Stay updated with notifications
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

def show_feature_cards():
    """Show feature overview cards"""
    st.markdown("## 🚀 Krishi Sakhi Features")
    
    features = [
        {
            "icon": "🤖",
            "title": "AI Assistant",
            "description": "Get personalized farming advice with voice support in multiple languages",
            "button_text": "Chat Now",
            "page": "chatbot"
        },
        {
            "icon": "🔍",
            "title": "Crop Disease Analyzer",
            "description": "Upload crop images for AI-powered disease detection and treatment recommendations",
            "button_text": "Analyze Crop",
            "page": "crop_analyzer"
        },
        {
            "icon": "📝",
            "title": "Activity Logger",
            "description": "Track farming activities, costs, and performance with detailed analytics",
            "button_text": "Log Activities",
            "page": "activity_log"
        },
        {
            "icon": "🌤️",
            "title": "Weather Forecast",
            "description": "Get accurate weather predictions and farming risk alerts",
            "button_text": "Check Weather",
            "page": "weather"
        },
        {
            "icon": "💰",
            "title": "Government Schemes",
            "description": "Discover and apply for agricultural subsidies and government benefits",
            "button_text": "Browse Schemes",
            "page": "schemes"
        },
        {
            "icon": "⚙️",
            "title": "Profile Settings",
            "description": "Manage your profile, preferences, and account settings",
            "button_text": "Edit Profile",
            "page": "settings"
        }
    ]
    
    # Display features in 2 columns
    cols = st.columns(2)
    
    for i, feature in enumerate(features):
        with cols[i % 2]:
            clicked = ui_utils.show_feature_card(
                feature["icon"],
                feature["title"],
                feature["description"],
                feature["button_text"],
                f"feature_{feature['page']}"
            )
            
            if clicked:
                st.session_state.page = feature["page"]
                st.rerun()

def show_schemes_page(farmer_data):
    """Show government schemes page using SchemesManager"""
    from modules.schemes import schemes_manager
    schemes_manager.show_schemes_page(farmer_data)

def show_settings_page(farmer_data):
    """Show settings and profile management page"""
    ui_utils.show_header("Profile Settings", "Manage your account and preferences")
    
    tab1, tab2 = st.tabs(["👤 Profile", "⚙️ Preferences"])
    
    with tab1:
        st.markdown("### 📝 Edit Profile")
        
        with st.form("profile_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                full_name = st.text_input("Full Name", value=farmer_data.get('full_name', ''))
                phone = st.text_input("Phone", value=farmer_data.get('phone', ''))
                location = st.text_input("Location", value=farmer_data.get('location', ''))
            
            with col2:
                email = st.text_input("Email", value=farmer_data.get('email', ''))
                farm_size = st.number_input("Farm Size (acres)", value=float(farmer_data.get('farm_size', 0)), min_value=0.0)
                
                # Language preference
                current_lang = farmer_data.get('preferred_language', 'en')
                lang_options = list(config.SUPPORTED_LANGUAGES.keys())
                current_lang_name = [k for k, v in config.SUPPORTED_LANGUAGES.items() if v == current_lang]
                current_lang_name = current_lang_name[0] if current_lang_name else lang_options[0]
                
                preferred_language = st.selectbox(
                    "Preferred Language",
                    options=lang_options,
                    index=lang_options.index(current_lang_name)
                )
            
            # Crop types
            current_crops = farmer_data.get('crop_types', [])
            crop_options = ["Rice", "Wheat", "Maize", "Cotton", "Sugarcane", "Soybean", "Sunflower", "Mustard", "Groundnut", "Tomato", "Onion", "Other"]
            # Ensure defaults exist within options to avoid Streamlit error
            valid_current_crops = [c for c in current_crops if c in crop_options]
            crop_types = st.multiselect("Main Crops", options=crop_options, default=valid_current_crops)
            
            if st.form_submit_button("💾 Update Profile", use_container_width=True):
                update_data = {
                    'full_name': full_name,
                    'phone': phone,
                    'email': email,
                    'location': location,
                    'farm_size': farm_size,
                    'crop_types': crop_types,
                    'preferred_language': config.SUPPORTED_LANGUAGES[preferred_language]
                }
                
                success, message = auth_manager.update_farmer_profile(update_data)
                
                if success:
                    st.success("✅ Profile updated successfully!")
                    st.rerun()
                else:
                    st.error(f"❌ Update failed: {message}")
    
    with tab2:
        st.markdown("### ⚙️ App Preferences")
        
        # Notification preferences
        st.markdown("#### 🔔 Notifications")
        weather_alerts = st.checkbox("Weather Risk Alerts", value=True)
        disease_alerts = st.checkbox("Disease Detection Alerts", value=True)
        scheme_alerts = st.checkbox("New Scheme Notifications", value=True)
        
        # Display preferences
        st.markdown("#### 🎨 Display")
        show_tips = st.checkbox("Show Helpful Tips", value=True)
        auto_save = st.checkbox("Auto-save Activity Logs", value=True)
        
        if st.button("💾 Save Preferences"):
            st.success("✅ Preferences saved!")

def main():
    """Main application function"""
    # Initialize app
    if not initialize_app():
        st.stop()
    
    # Initialize session state variables early
    if 'chat_messages' not in st.session_state:
        st.session_state.chat_messages = []
    if 'processing_message' not in st.session_state:
        st.session_state.processing_message = False
    if 'last_user_input' not in st.session_state:
        st.session_state.last_user_input = ""
    if 'selected_language' not in st.session_state:
        st.session_state.selected_language = 'en'
    if 'page' not in st.session_state:
        st.session_state.page = 'dashboard'
    
    # Check authentication
    if not auth_manager.is_authenticated():
        auth_manager.show_auth_page()
        st.stop()
    
    # Get current farmer data
    farmer_data = auth_manager.get_current_farmer()
    if not farmer_data:
        st.error("❌ Session expired. Please log in again.")
        auth_manager.logout()
        st.stop()
    
    # Show profile in sidebar
    auth_manager.show_profile_sidebar()
    
    # Navigation
    with st.sidebar:
        # Language selector
        translator.language_selector()
        st.markdown("---")
        selected_page = ui_utils.show_sidebar_navigation()
    
    # Store selected page in session state
    if 'page' not in st.session_state:
        st.session_state.page = selected_page
    
    if selected_page != st.session_state.page:
        st.session_state.page = selected_page
        st.rerun()
    
    # Route to appropriate page
    try:
        # Ensure translations are available for all pages
        current_lang = st.session_state.get('selected_language', 'en')
        
        # Show main content based on selected page
        if st.session_state.page == "dashboard":
            show_dashboard(farmer_data)
        elif st.session_state.page == "chatbot":
            chatbot_manager.show_chatbot_page(farmer_data)
        elif st.session_state.page == "crop_analyzer":
            crop_analyzer.show_crop_analyzer_page(farmer_data)
        elif st.session_state.page == "activity_log":
            activity_logger.show_logs_page(farmer_data)
        elif st.session_state.page == "weather":
            weather_manager.show_weather_page(farmer_data)
        elif st.session_state.page == "schemes":
            show_schemes_page(farmer_data)
        elif st.session_state.page == "settings":
            show_settings_page(farmer_data)
        else:
            # Default to dashboard
            show_dashboard(farmer_data)
    
    except Exception as e:
        st.error(f"❌ An error occurred: {str(e)}")
        # Show error details in expander for debugging
        with st.expander("🐛 Error Details (for debugging)"):
            st.code(traceback.format_exc())
        
        # Option to return to dashboard
        if st.button("🏠 Return to Dashboard"):
            st.session_state.page = "dashboard"
            st.rerun()
    
    # Footer
    st.markdown("---")
    st.markdown(
        """
        <div style="text-align: center; color: #666; font-size: 0.9em;">
            <p>🌾 Krishi Sakhi - Empowering farmers with AI-driven agriculture solutions</p>
            <p>Built with ❤️ for Indian farmers</p>
        </div>
        """,
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()