# Placeholder for auth.py
import streamlit as st
import re
from typing import Dict, Any, Optional, Tuple
from utils.db_utils import db_manager
from KrishiSakhi.config import config

class AuthManager:
    """Authentication manager for Krishi Sakhi application"""
    
    def __init__(self):
        self.initialize_session_state()
    
    def initialize_session_state(self):
        """Initialize session state variables"""
        if 'authenticated' not in st.session_state:
            st.session_state.authenticated = False
        if 'farmer_data' not in st.session_state:
            st.session_state.farmer_data = None
        if 'show_register' not in st.session_state:
            st.session_state.show_register = False
    
    def is_authenticated(self) -> bool:
        """Check if user is authenticated"""
        return st.session_state.get('authenticated', False)
    
    def get_current_farmer(self) -> Optional[Dict[str, Any]]:
        """Get current authenticated farmer data"""
        return st.session_state.get('farmer_data')
    
    def get_farmer_id(self) -> Optional[int]:
        """Get current farmer ID"""
        farmer_data = self.get_current_farmer()
        return farmer_data['id'] if farmer_data else None
    
    def validate_email(self, email: str) -> bool:
        """Validate email format"""
        if not email:
            return True  # Email is optional
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None
    
    def validate_phone(self, phone: str) -> bool:
        """Validate Indian phone number format"""
        if not phone:
            return True  # Phone is optional
        # Remove spaces, hyphens, and plus signs
        cleaned_phone = re.sub(r'[\s\-\+]', '', phone)
        # Check for 10 digits (with or without country code)
        return len(cleaned_phone) in [10, 12] and cleaned_phone.isdigit()
    
    def validate_username(self, username: str) -> Tuple[bool, str]:
        """Validate username"""
        if len(username) < 3:
            return False, "Username must be at least 3 characters long"
        if len(username) > 20:
            return False, "Username must be less than 20 characters"
        if not re.match(r'^[a-zA-Z0-9_]+$', username):
            return False, "Username can only contain letters, numbers, and underscores"
        return True, ""
    
    def validate_password(self, password: str) -> Tuple[bool, str]:
        """Validate password strength"""
        if len(password) < 6:
            return False, "Password must be at least 6 characters long"
        if len(password) > 50:
            return False, "Password is too long"
        return True, ""
    
    def show_login_form(self):
        """Display login form"""
        st.markdown("### 🔐 Login to Krishi Sakhi")
        
        with st.form("login_form", clear_on_submit=False):
            username = st.text_input("Username", placeholder="Enter your username")
            password = st.text_input("Password", type="password", placeholder="Enter your password")
            
            col1, col2, col3 = st.columns([1, 1, 1])
            
            with col2:
                login_button = st.form_submit_button("🚪 Login", use_container_width=True)
            
            if login_button:
                if not username or not password:
                    st.error("Please enter both username and password")
                else:
                    farmer_data = db_manager.authenticate_farmer(username, password)
                    
                    if farmer_data:
                        st.session_state.authenticated = True
                        st.session_state.farmer_data = farmer_data
                        st.success(f"Welcome back, {farmer_data['full_name']}! 🌾")
                        st.rerun()
                    else:
                        st.error("Invalid username or password")
        
        st.markdown("---")
        
        # Register option
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("📝 Don't have an account? Register here", use_container_width=True):
                st.session_state.show_register = True
                st.rerun()
    
    def show_register_form(self):
        """Display registration form"""
        st.markdown("### 📝 Register for Krishi Sakhi")
        
        with st.form("register_form", clear_on_submit=False):
            col1, col2 = st.columns(2)
            
            with col1:
                username = st.text_input("Username *", placeholder="Choose a unique username")
                full_name = st.text_input("Full Name *", placeholder="Your full name")
                phone = st.text_input("Phone Number", placeholder="+91-9876543210")
                preferred_language = st.selectbox(
                    "Preferred Language",
                    options=list(config.SUPPORTED_LANGUAGES.keys()),
                    index=0
                )
            
            with col2:
                password = st.text_input("Password *", type="password", placeholder="Minimum 6 characters")
                confirm_password = st.text_input("Confirm Password *", type="password", placeholder="Confirm your password")
                email = st.text_input("Email", placeholder="your.email@example.com")
                location = st.text_input("Location", placeholder="Village, District, State")
            
            # Farm details
            st.markdown("#### 🚜 Farm Information")
            farm_col1, farm_col2 = st.columns(2)
            
            with farm_col1:
                farm_size = st.number_input("Farm Size (acres)", min_value=0.0, value=1.0, step=0.1)
                
            with farm_col2:
                crop_options = [
                    "Rice", "Wheat", "Maize", "Cotton", "Sugarcane", "Soybean",
                    "Bajra", "Jowar", "Barley", "Groundnut", "Sunflower",
                    "Mustard", "Sesame", "Potato", "Onion", "Tomato", "Other"
                ]
                crop_types = st.multiselect(
                    "Main Crops Grown",
                    options=crop_options,
                    default=[]
                )
            
            # Submit button
            col1, col2, col3 = st.columns([1, 1, 1])
            with col2:
                register_button = st.form_submit_button("🌱 Create Account", use_container_width=True)
            
            if register_button:
                # Validation
                errors = []
                
                if not username or not full_name or not password or not confirm_password:
                    errors.append("Please fill all required fields marked with *")
                
                if password != confirm_password:
                    errors.append("Passwords do not match")
                
                username_valid, username_error = self.validate_username(username)
                if not username_valid:
                    errors.append(username_error)
                
                password_valid, password_error = self.validate_password(password)
                if not password_valid:
                    errors.append(password_error)
                
                if email and not self.validate_email(email):
                    errors.append("Please enter a valid email address")
                
                if phone and not self.validate_phone(phone):
                    errors.append("Please enter a valid phone number")
                
                if not crop_types:
                    errors.append("Please select at least one crop type")
                
                if errors:
                    for error in errors:
                        st.error(error)
                else:
                    # Create farmer account
                    farmer_data = {
                        'username': username.lower().strip(),
                        'password': password,
                        'full_name': full_name.strip(),
                        'phone': phone.strip() if phone else '',
                        'email': email.lower().strip() if email else '',
                        'location': location.strip() if location else '',
                        'farm_size': farm_size,
                        'crop_types': crop_types,
                        'preferred_language': config.SUPPORTED_LANGUAGES[preferred_language]
                    }
                    
                    success, message = db_manager.create_farmer(farmer_data)
                    
                    if success:
                        st.success("✅ Account created successfully! Please login now.")
                        st.balloons()
                        st.session_state.show_register = False
                        st.rerun()
                    else:
                        st.error(f"❌ Registration failed: {message}")
        
        st.markdown("---")
        
        # Back to login
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("🔐 Already have an account? Login here", use_container_width=True):
                st.session_state.show_register = False
                st.rerun()
    
    def show_auth_page(self):
        """Main authentication page"""
        # Header
        st.markdown(
            """
            <div style="text-align: center; padding: 2rem 0;">
                <h1 style="color: #2E8B57;">🌾 Krishi Sakhi</h1>
                <p style="font-size: 1.2em; color: #666;">Your Smart Farming Assistant</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        # Show appropriate form
        if st.session_state.get('show_register', False):
            self.show_register_form()
        else:
            self.show_login_form()
        
        # Footer
        st.markdown("---")
        st.markdown(
            """
            <div style="text-align: center; color: #888; font-size: 0.9em;">
                <p>🌱 Empowering farmers with AI-driven agriculture solutions</p>
            </div>
            """,
            unsafe_allow_html=True
        )
    
    def show_profile_sidebar(self):
        """Display user profile in sidebar"""
        farmer_data = self.get_current_farmer()
        
        if farmer_data:
            with st.sidebar:
                st.markdown("### 👨‍🌾 Profile")
                
                # Profile info
                st.markdown(f"**Name:** {farmer_data['full_name']}")
                st.markdown(f"**Username:** @{farmer_data['username']}")
                
                if farmer_data.get('location'):
                    st.markdown(f"**📍 Location:** {farmer_data['location']}")
                
                if farmer_data.get('farm_size'):
                    st.markdown(f"**🚜 Farm Size:** {farmer_data['farm_size']} acres")
                
                if farmer_data.get('crop_types'):
                    crops = ', '.join(farmer_data['crop_types'])
                    st.markdown(f"**🌾 Crops:** {crops}")
                
                st.markdown("---")
                
                # Quick actions
                if st.button("⚙️ Edit Profile", use_container_width=True):
                    st.session_state.show_profile_edit = True
                
                if st.button("🚪 Logout", use_container_width=True):
                    self.logout()
    
    def logout(self):
        """Logout current user"""
        # Clear session state
        for key in ['authenticated', 'farmer_data', 'show_register', 'show_profile_edit']:
            if key in st.session_state:
                del st.session_state[key]
        
        st.success("Logged out successfully!")
        st.rerun()
    
    def update_farmer_profile(self, update_data: Dict[str, Any]) -> Tuple[bool, str]:
        """Update current farmer's profile"""
        farmer_id = self.get_farmer_id()
        if not farmer_id:
            return False, "No authenticated user found"
        
        success, message = db_manager.update_farmer_profile(farmer_id, update_data)
        
        if success:
            # Refresh farmer data in session
            updated_farmer = db_manager.get_farmer_by_id(farmer_id)
            if updated_farmer:
                st.session_state.farmer_data = updated_farmer
        
        return success, message
    
    def require_auth(self, func):
        """Decorator to require authentication for functions"""
        def wrapper(*args, **kwargs):
            if not self.is_authenticated():
                self.show_auth_page()
                return None
            return func(*args, **kwargs)
        return wrapper

# Global auth manager instance
auth_manager = AuthManager()