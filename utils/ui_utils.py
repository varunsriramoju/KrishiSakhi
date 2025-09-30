# Placeholder for ui_utils.py
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
from typing import Dict, List, Any, Optional, Tuple
import base64
from io import BytesIO
from PIL import Image
import json
from utils.translations import translator

class UIUtils:
    """Utility functions for Streamlit UI components"""
    
    @staticmethod
    def show_header(title: str, subtitle: str = "", icon: str = "🌾"):
        """Display app header with title and subtitle"""
        st.markdown(
            f"""
            <div style="text-align: center; padding: 1rem 0; background: linear-gradient(90deg, #2E8B57, #90EE90); 
                        border-radius: 10px; margin-bottom: 2rem;">
                <h1 style="color: white; margin: 0;">{icon} {title}</h1>
                {f'<p style="color: white; font-size: 1.1em; margin: 0.5rem 0;">{subtitle}</p>' if subtitle else ''}
            </div>
            """,
            unsafe_allow_html=True
        )
    
    @staticmethod
    def show_metric_card(title: str, value: str, delta: str = "", color: str = "#2E8B57"):
        """Display a metric card with value and optional delta"""
        delta_html = f'<p style="color: #666; font-size: 0.9em; margin: 0;">{delta}</p>' if delta else ''
        
        st.markdown(
            f"""
            <div style="background: white; padding: 1.5rem; border-radius: 10px; 
                        box-shadow: 0 2px 4px rgba(0,0,0,0.1); text-align: center; 
                        border-left: 4px solid {color};">
                <h3 style="color: {color}; margin: 0; font-size: 1.1em;">{title}</h3>
                <h2 style="color: #333; margin: 0.5rem 0; font-size: 2em;">{value}</h2>
                {delta_html}
            </div>
            """,
            unsafe_allow_html=True
        )
    
    @staticmethod
    def show_notification(message: str, notification_type: str = "info", auto_dismiss: bool = True):
        """Display notification banner"""
        if notification_type == "success":
            st.success(message)
        elif notification_type == "warning":
            st.warning(message)
        elif notification_type == "error":
            st.error(message)
        else:
            st.info(message)
    
    @staticmethod
    def show_weather_card(weather_data: Dict[str, Any]):
        """Display weather information card"""
        if not weather_data:
            st.error("Weather data not available")
            return
        
        # Main weather info
        temp = weather_data.get('temperature', 0)
        humidity = weather_data.get('humidity', 0)
        description = weather_data.get('description', 'Clear')
        wind_speed = weather_data.get('wind_speed', 0)
        
        # Weather icon mapping
        weather_icons = {
            'clear': '☀️',
            'clouds': '☁️',
            'rain': '🌧️',
            'thunderstorm': '⛈️',
            'snow': '❄️',
            'mist': '🌫️',
            'fog': '🌫️'
        }
        
        icon = weather_icons.get(description.lower(), '🌤️')
        
        st.markdown(
            f"""
            <div style="background: linear-gradient(135deg, #87CEEB, #4682B4); 
                        padding: 2rem; border-radius: 15px; color: white; text-align: center;">
                <div style="font-size: 3em; margin-bottom: 1rem;">{icon}</div>
                <h2 style="margin: 0; font-size: 2.5em;">{temp}°C</h2>
                <p style="margin: 0.5rem 0; font-size: 1.2em; text-transform: capitalize;">{description}</p>
                <div style="display: flex; justify-content: space-around; margin-top: 1.5rem;">
                    <div>
                        <p style="margin: 0; font-size: 0.9em; opacity: 0.8;">Humidity</p>
                        <p style="margin: 0; font-size: 1.1em; font-weight: bold;">{humidity}%</p>
                    </div>
                    <div>
                        <p style="margin: 0; font-size: 0.9em; opacity: 0.8;">Wind</p>
                        <p style="margin: 0; font-size: 1.1em; font-weight: bold;">{wind_speed} km/h</p>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
    
    @staticmethod
    def show_activity_timeline(activities: List[Dict[str, Any]]):
        """Display activity timeline"""
        if not activities:
            st.info(translator.get_text("no_activities"))
            return
        
        for activity in activities:
            activity_date = activity.get('activity_date', 'Unknown')
            activity_type = activity.get('activity_type', 'Unknown')
            description = activity.get('description', '')
            crop_name = activity.get('crop_name', '')
            cost = activity.get('cost', 0)
            
            # Activity type icons
            activity_icons = {
                'planting': '🌱',
                'watering': '💧',
                'fertilizing': '🧪',
                'harvesting': '🌾',
                'weeding': '🌿',
                'pesticide': '🐛',
                'other': '📝'
            }
            
            icon = activity_icons.get(activity_type.lower(), '📝')
            
            with st.container():
                col1, col2 = st.columns([1, 4])
                
                with col1:
                    st.markdown(f"### {icon}")
                    st.markdown(f"**{activity_date}**")
                
                with col2:
                    st.markdown(f"**{activity_type.title()}** {f'- {crop_name}' if crop_name else ''}")
                    if description:
                        st.markdown(f"*{description}*")
                    if cost > 0:
                        st.markdown(f"💰 Cost: ₹{cost:,.2f}")
                
                st.markdown("---")
    
    @staticmethod
    def show_crop_analysis_result(analysis_result: Dict[str, Any]):
        """Display crop disease analysis result"""
        if not analysis_result:
            return
        
        disease = analysis_result.get('disease_detected', 'Unknown')
        confidence = analysis_result.get('confidence_score', 0)
        recommendations = analysis_result.get('recommendations', [])
        
        # Confidence color coding
        if confidence >= 0.8:
            confidence_color = "#28a745"  # Green
            confidence_text = "High"
        elif confidence >= 0.6:
            confidence_color = "#ffc107"  # Yellow
            confidence_text = "Medium"
        else:
            confidence_color = "#dc3545"  # Red
            confidence_text = "Low"
        
        # Disease detected card
        st.markdown(
            f"""
            <div style="background: white; padding: 1.5rem; border-radius: 10px; 
                        box-shadow: 0 2px 8px rgba(0,0,0,0.1); margin: 1rem 0;">
                <h3 style="color: #333; margin: 0 0 1rem 0;">🔍 Analysis Result</h3>
                <div style="background: #f8f9fa; padding: 1rem; border-radius: 8px; margin-bottom: 1rem;">
                    <p style="margin: 0; font-size: 1.1em;"><strong>Disease Detected:</strong> {disease}</p>
                    <p style="margin: 0.5rem 0 0 0;">
                        <strong>Confidence:</strong> 
                        <span style="color: {confidence_color}; font-weight: bold;">
                            {confidence:.1%} ({confidence_text})
                        </span>
                    </p>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        # Recommendations
        if recommendations:
            st.markdown("### 💡 Recommendations")
            for i, rec in enumerate(recommendations, 1):
                st.markdown(f"**{i}.** {rec}")
    
    @staticmethod
    def show_data_table(data: List[Dict[str, Any]], title: str = "", columns: List[str] = None):
        """Display data in a formatted table"""
        if not data:
            st.info(f"No {title.lower()} data available")
            return
        
        df = pd.DataFrame(data)
        
        if columns:
            # Show only specified columns if they exist
            available_cols = [col for col in columns if col in df.columns]
            if available_cols:
                df = df[available_cols]
        
        if title:
            st.markdown(f"### {title}")
        
        st.dataframe(df, use_container_width=True)
    
    @staticmethod
    def show_chart(data: List[Dict[str, Any]], chart_type: str = "line", 
                   x_col: str = "date", y_col: str = "value", title: str = ""):
        """Display various types of charts"""
        if not data:
            st.info("No data available for chart")
            return
        
        df = pd.DataFrame(data)
        
        if x_col not in df.columns or y_col not in df.columns:
            st.error(f"Required columns '{x_col}' or '{y_col}' not found in data")
            return
        
        if chart_type == "line":
            fig = px.line(df, x=x_col, y=y_col, title=title)
        elif chart_type == "bar":
            fig = px.bar(df, x=x_col, y=y_col, title=title)
        elif chart_type == "pie":
            fig = px.pie(df, names=x_col, values=y_col, title=title)
        else:
            st.error(f"Unsupported chart type: {chart_type}")
            return
        
        fig.update_layout(
            plot_bgcolor='rgba(0,0,0,0)',
            paper_bgcolor='rgba(0,0,0,0)',
        )
        
        st.plotly_chart(fig, use_container_width=True)
    
    @staticmethod
    def show_image_upload(key: str = "image_upload", 
                         accepted_types: List[str] = None) -> Optional[Image.Image]:
        """Display image upload widget and return PIL Image"""
        if accepted_types is None:
            accepted_types = ['png', 'jpg', 'jpeg']
        
        uploaded_file = st.file_uploader(
            "Choose an image...",
            type=accepted_types,
            key=key
        )
        
        if uploaded_file is not None:
            image = Image.open(uploaded_file)
            return image
        
        return None
    
    @staticmethod
    def show_loading_spinner(text: str = "Loading..."):
        """Display loading spinner with text"""
        with st.spinner(text):
            pass
    
    @staticmethod
    def show_progress_bar(progress: float, text: str = ""):
        """Display progress bar"""
        progress_bar = st.progress(progress)
        if text:
            st.text(text)
        return progress_bar
    
    @staticmethod
    def show_sidebar_navigation() -> str:
        """Display sidebar navigation menu"""
        # Import here to avoid circular imports
        try:
            from utils.translations import translator
            t = translator.get_text
        except:
            # Fallback if translations not available
            def t(key): return key
        
        st.markdown("### 🌾 Navigation")
        
        # Navigation options with translations
        nav_options = {
            f"🏠 {t('dashboard')}": "dashboard",
            f"🤖 {t('chatbot')}": "chatbot", 
            f"🔍 {t('crop_analyzer')}": "crop_analyzer",
            f"📝 {t('activity_log')}": "activity_log",
            f"🌤️ {t('weather')}": "weather",
            f"🏛️ {t('schemes')}": "schemes",
            f"⚙️ {t('settings')}": "settings"
        }
        
        # Get current page from session state
        current_page = st.session_state.get('page', 'dashboard')
        
        # Display navigation buttons
        for display_name, page_key in nav_options.items():
            button_type = "primary" if page_key == current_page else "secondary"
            if st.button(display_name, key=f"sidebar_nav_{page_key}", use_container_width=True, type=button_type):
                return page_key
        
        # Return current page if no button was clicked
        return current_page
    
    @staticmethod
    def show_confirmation_dialog(message: str, key: str = "confirm") -> bool:
        """Show confirmation dialog"""
        if st.button(f"⚠️ {message}", key=key):
            return st.confirm("Are you sure?")
        return False
    
    @staticmethod
    def format_currency(amount: float) -> str:
        """Format currency in Indian Rupees"""
        return f"₹{amount:,.2f}"
    
    @staticmethod
    def format_date(date_str: str, format_type: str = "readable") -> str:
        """Format date string"""
        try:
            if isinstance(date_str, str):
                date_obj = datetime.strptime(date_str, "%Y-%m-%d")
            else:
                date_obj = date_str
            
            if format_type == "readable":
                return date_obj.strftime("%B %d, %Y")
            elif format_type == "short":
                return date_obj.strftime("%d/%m/%Y")
            else:
                return date_obj.strftime("%Y-%m-%d")
        except:
            return date_str
    
    @staticmethod
    def show_empty_state(icon: str, title: str, description: str, action_text: str = ""):
        """Display empty state with call to action"""
        st.markdown(
            f"""
            <div style="text-align: center; padding: 3rem 1rem; color: #666;">
                <div style="font-size: 4em; margin-bottom: 1rem;">{icon}</div>
                <h3 style="color: #333; margin-bottom: 0.5rem;">{title}</h3>
                <p style="font-size: 1.1em; margin-bottom: 2rem;">{description}</p>
                {f'<p style="font-size: 1em; color: #2E8B57;"><strong>{action_text}</strong></p>' if action_text else ''}
            </div>
            """,
            unsafe_allow_html=True
        )
    
    @staticmethod
    def get_image_base64(image: Image.Image) -> str:
        """Convert PIL Image to base64 string"""
        buffer = BytesIO()
        image.save(buffer, format="PNG")
        img_data = buffer.getvalue()
        return base64.b64encode(img_data).decode()
    
    @staticmethod
    def show_feature_card(icon: str, title: str, description: str, 
                         button_text: str = "", button_key: str = "") -> bool:
        """Display feature card with optional button"""
        clicked = False
        
        st.markdown(
            f"""
            <div style="background: white; padding: 2rem; border-radius: 15px; 
                        box-shadow: 0 4px 6px rgba(0,0,0,0.1); text-align: center; 
                        margin: 1rem 0; border: 1px solid #e0e0e0;">
                <div style="font-size: 3em; margin-bottom: 1rem;">{icon}</div>
                <h3 style="color: #333; margin-bottom: 1rem;">{title}</h3>
                <p style="color: #666; line-height: 1.6;">{description}</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        if button_text and button_key:
            clicked = st.button(button_text, key=button_key, use_container_width=True)
        
        return clicked

# Global UI utilities instance
ui_utils = UIUtils()