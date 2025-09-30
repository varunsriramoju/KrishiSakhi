# Placeholder for schemes.py
import streamlit as st
import json
import os
import requests
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
import re
from KrishiSakhi.config import config
from utils.db_utils import db_manager
from utils.ui_utils import ui_utils

class SchemesManager:
    """Government schemes and subsidies manager"""
    
    def __init__(self):
        self.schemes_data = {}
        self.load_schemes_data()
        
        # Scheme categories
        self.categories = {
            "income_support": "💰 Income Support",
            "crop_insurance": "🛡️ Crop Insurance", 
            "credit_schemes": "🏦 Credit & Loans",
            "subsidies": "💸 Subsidies",
            "technology": "📱 Technology Support",
            "organic_farming": "🌿 Organic Farming",
            "women_farmers": "👩‍🌾 Women Farmers",
            "young_farmers": "👨‍💼 Young Farmers"
        }
        
        # Eligibility criteria types
        self.eligibility_types = [
            "land_ownership", "farm_size", "income_limit", "age_limit",
            "gender", "caste", "crop_type", "location", "bank_account"
        ]
    
    def load_schemes_data(self):
        """Load schemes data from JSON file"""
        try:
            schemes_path = config.SCHEMES_DATA_PATH
            if os.path.exists(schemes_path):
                with open(schemes_path, 'r', encoding='utf-8') as f:
                    self.schemes_data = json.load(f)
            else:
                # Create default schemes file
                self.create_default_schemes_file()
        except Exception as e:
            st.warning(f"Could not load schemes data: {str(e)}")
            self.create_default_schemes_file()
    
    def create_default_schemes_file(self):
        """Create default government schemes database"""
        default_schemes = {
            "pm_kisan": {
                "name": "PM-KISAN (Pradhan Mantri Kisan Samman Nidhi)",
                "category": "income_support",
                "description": "Direct income support scheme providing financial assistance to farmer families",
                "benefits": [
                    "₹6,000 per year in three equal installments",
                    "Direct benefit transfer to bank account",
                    "No need to visit government offices",
                    "Online application and status tracking"
                ],
                "eligibility": {
                    "land_ownership": "Small and marginal farmer families",
                    "farm_size": "Up to 2 hectares of cultivable land",
                    "exclusions": "Income tax payers, government employees excluded"
                },
                "documents_required": [
                    "Aadhaar Card",
                    "Bank Account Details",
                    "Land Records (Khatauni/Khata Number)",
                    "Mobile Number"
                ],
                "how_to_apply": {
                    "online": "https://pmkisan.gov.in/",
                    "offline": "Visit nearest CSC or Agricultural Office",
                    "helpline": "155261 or 1800-115-526"
                },
                "status": "active",
                "launched_year": 2019,
                "coverage": "All India",
                "ministry": "Ministry of Agriculture and Farmers Welfare"
            },
            
            "pmfby": {
                "name": "Pradhan Mantri Fasal Bima Yojana (PMFBY)",
                "category": "crop_insurance",
                "description": "Comprehensive crop insurance scheme protecting farmers against crop losses",
                "benefits": [
                    "Maximum 2% premium for Kharif crops",
                    "Maximum 1.5% premium for Rabi crops", 
                    "Maximum 5% premium for horticultural crops",
                    "Coverage for all stages of crop cycle",
                    "Quick settlement of claims"
                ],
                "eligibility": {
                    "farmers": "All farmers including sharecroppers and tenant farmers",
                    "crops": "All food grains, oilseeds, annual commercial/horticultural crops",
                    "area": "Notified areas for notified crops"
                },
                "documents_required": [
                    "Aadhaar Card",
                    "Bank Account Details",
                    "Land Records",
                    "Sowing Certificate (if tenant farmer)",
                    "Previous year's insurance policy (if any)"
                ],
                "how_to_apply": {
                    "online": "https://pmfby.gov.in/",
                    "offline": "Nearest bank branch, CSC, or insurance company office",
                    "helpline": "1800-266-0004"
                },
                "status": "active",
                "launched_year": 2016,
                "coverage": "All India",
                "ministry": "Ministry of Agriculture and Farmers Welfare"
            },
            
            "kcc": {
                "name": "Kisan Credit Card (KCC)",
                "category": "credit_schemes",
                "description": "Credit facility for farmers to meet their agricultural and allied financing needs",
                "benefits": [
                    "Credit limit up to ₹3 lakh without collateral",
                    "Interest rate as low as 7% per annum",
                    "Interest subvention of 3% for timely repayment",
                    "Flexible repayment terms",
                    "Coverage for crop loans and allied activities"
                ],
                "eligibility": {
                    "farmers": "All farmers - individual/joint cultivators",
                    "land": "Owner cultivators and tenant farmers",
                    "activities": "Agriculture and allied activities like animal husbandry, fisheries"
                },
                "documents_required": [
                    "Application form with photograph",
                    "Identity Proof (Aadhaar/Voter ID)",
                    "Address Proof",
                    "Land documents",
                    "Income Proof (for non-farmer activities)"
                ],
                "how_to_apply": {
                    "offline": "Visit nearest bank branch",
                    "banks": "All public and private sector banks",
                    "helpline": "Contact your bank's customer service"
                },
                "status": "active",
                "launched_year": 1998,
                "coverage": "All India",
                "ministry": "Ministry of Agriculture and Farmers Welfare"
            },
            
            "soil_health_card": {
                "name": "Soil Health Card Scheme",
                "category": "technology",
                "description": "Scheme to issue soil health cards to farmers for appropriate nutrient management",
                "benefits": [
                    "Free soil testing",
                    "Nutrient status of soil and fertilizer recommendations",
                    "Soil health improvement measures",
                    "Increased crop productivity",
                    "Reduced fertilizer costs"
                ],
                "eligibility": {
                    "farmers": "All farmers across India",
                    "coverage": "Every 3 years for irrigated areas, every 2 years for rainfed areas"
                },
                "documents_required": [
                    "Land ownership documents",
                    "Aadhaar Card",
                    "Mobile Number"
                ],
                "how_to_apply": {
                    "offline": "Contact local Agriculture Extension Officer or Soil Testing Laboratory",
                    "online": "State agriculture department websites"
                },
                "status": "active",
                "launched_year": 2015,
                "coverage": "All India",
                "ministry": "Ministry of Agriculture and Farmers Welfare"
            },
            
            "paramparagat_krishi": {
                "name": "Paramparagat Krishi Vikas Yojana (PKVY)",
                "category": "organic_farming",
                "description": "Scheme to promote organic farming through cluster approach",
                "benefits": [
                    "₹50,000 per hectare over 3 years",
                    "Cluster formation of 50 acres",
                    "Organic inputs support",
                    "Certification support",
                    "Market linkage assistance"
                ],
                "eligibility": {
                    "farmers": "Farmers willing to adopt organic farming",
                    "cluster": "Minimum 20 farmers with 50 acres",
                    "crops": "All crops suitable for organic farming"
                },
                "documents_required": [
                    "Application form",
                    "Land documents", 
                    "Aadhaar Card",
                    "Bank Account Details",
                    "Group formation documents"
                ],
                "how_to_apply": {
                    "offline": "Through State Agriculture Department",
                    "process": "Form farmer groups and contact district officials"
                },
                "status": "active",
                "launched_year": 2015,
                "coverage": "All India",
                "ministry": "Ministry of Agriculture and Farmers Welfare"
            },
            
            "mahila_kisan": {
                "name": "Mahila Kisan Sashaktikaran Pariyojana (MKSP)",
                "category": "women_farmers",
                "description": "Scheme to enhance opportunities for women in agriculture",
                "benefits": [
                    "Capacity building of women farmers",
                    "Skill development programs",
                    "Technology demonstration",
                    "Market linkage support",
                    "Formation of women self-help groups"
                ],
                "eligibility": {
                    "target": "Women farmers and rural women",
                    "focus": "Women involved in agriculture and allied activities"
                },
                "documents_required": [
                    "Aadhaar Card",
                    "Bank Account Details",
                    "Self-Help Group membership (if applicable)"
                ],
                "how_to_apply": {
                    "offline": "Contact local Agriculture Extension Officer or Women Development Officer",
                    "process": "Through existing schemes like NRLM, NFSM"
                },
                "status": "active",
                "launched_year": 2010,
                "coverage": "All India",
                "ministry": "Ministry of Agriculture and Farmers Welfare"
            }
        }
        
        # Save to file
        try:
            os.makedirs(os.path.dirname(config.SCHEMES_DATA_PATH), exist_ok=True)
            with open(config.SCHEMES_DATA_PATH, 'w', encoding='utf-8') as f:
                json.dump(default_schemes, f, indent=2, ensure_ascii=False)
            self.schemes_data = default_schemes
        except Exception as e:
            st.error(f"Could not create default schemes file: {str(e)}")
    
    def filter_schemes_by_eligibility(self, farmer_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Filter schemes based on farmer's profile"""
        eligible_schemes = []
        farm_size = farmer_data.get('farm_size', 0)
        location = farmer_data.get('location', '').lower()
        crops = farmer_data.get('crop_types', [])
        
        for scheme_id, scheme in self.schemes_data.items():
            eligibility_score = 0
            total_criteria = 0
            
            # Check farm size eligibility
            eligibility = scheme.get('eligibility', {})
            
            # Simple eligibility scoring
            if 'farm_size' in eligibility:
                total_criteria += 1
                if farm_size <= 5:  # Small/marginal farmer
                    eligibility_score += 1
            
            # Location check (simplified)
            if scheme.get('coverage') == 'All India':
                eligibility_score += 1
                total_criteria += 1
            
            # Calculate eligibility percentage
            if total_criteria > 0:
                eligibility_percentage = (eligibility_score / total_criteria) * 100
                scheme_copy = scheme.copy()
                scheme_copy['id'] = scheme_id
                scheme_copy['eligibility_percentage'] = eligibility_percentage
                eligible_schemes.append(scheme_copy)
            else:
                # If no specific criteria, assume eligible
                scheme_copy = scheme.copy()
                scheme_copy['id'] = scheme_id
                scheme_copy['eligibility_percentage'] = 80
                eligible_schemes.append(scheme_copy)
        
        # Sort by eligibility percentage
        eligible_schemes.sort(key=lambda x: x['eligibility_percentage'], reverse=True)
        return eligible_schemes
    
    def show_scheme_card(self, scheme: Dict[str, Any]):
        """Display individual scheme information card"""
        scheme_name = scheme.get('name', 'Unknown Scheme')
        category = scheme.get('category', 'general')
        description = scheme.get('description', 'No description available')
        status = scheme.get('status', 'unknown')
        eligibility_percentage = scheme.get('eligibility_percentage', 0)
        
        # Status color coding
        status_colors = {
            'active': '#28a745',
            'inactive': '#dc3545', 
            'upcoming': '#ffc107'
        }
        status_color = status_colors.get(status, '#6c757d')
        
        # Eligibility color coding
        if eligibility_percentage >= 80:
            eligibility_color = '#28a745'  # Green
            eligibility_text = 'Highly Eligible'
        elif eligibility_percentage >= 60:
            eligibility_color = '#ffc107'  # Yellow
            eligibility_text = 'Moderately Eligible'
        else:
            eligibility_color = '#dc3545'  # Red
            eligibility_text = 'Check Eligibility'
        
        # Category icon
        category_icons = {
            'income_support': '💰',
            'crop_insurance': '🛡️',
            'credit_schemes': '🏦',
            'subsidies': '💸',
            'technology': '📱',
            'organic_farming': '🌿',
            'women_farmers': '👩‍🌾',
            'young_farmers': '👨‍💼'
        }
        category_icon = category_icons.get(category, '📋')
        
        with st.container():
            st.markdown(
                f"""
                <div style="background: white; padding: 2rem; border-radius: 15px; 
                            box-shadow: 0 4px 6px rgba(0,0,0,0.1); margin: 1rem 0;
                            border-left: 5px solid {status_color};">
                    <div style="display: flex; justify-content: between; align-items: center; margin-bottom: 1rem;">
                        <h3 style="color: #333; margin: 0; flex: 1;">{category_icon} {scheme_name}</h3>
                        <span style="background: {eligibility_color}; color: white; padding: 0.3rem 0.8rem; 
                                     border-radius: 20px; font-size: 0.8em; font-weight: bold;">
                            {eligibility_text}
                        </span>
                    </div>
                    <p style="color: #666; line-height: 1.6; margin-bottom: 1rem;">{description}</p>
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <span style="background: {status_color}; color: white; padding: 0.2rem 0.6rem; 
                                     border-radius: 15px; font-size: 0.8em;">
                            {status.title()}
                        </span>
                        <span style="color: #666; font-size: 0.9em;">
                            Ministry: {scheme.get('ministry', 'N/A')}
                        </span>
                    </div>
                </div>
                """,
                unsafe_allow_html=True
            )
            
            # Expandable details
            with st.expander(f"📋 View Details - {scheme_name}"):
                
                # Benefits
                benefits = scheme.get('benefits', [])
                if benefits:
                    st.markdown("#### 💰 Benefits:")
                    for benefit in benefits:
                        st.markdown(f"• {benefit}")
                
                # Eligibility
                eligibility = scheme.get('eligibility', {})
                if eligibility:
                    st.markdown("#### ✅ Eligibility Criteria:")
                    for key, value in eligibility.items():
                        st.markdown(f"**{key.replace('_', ' ').title()}:** {value}")
                
                # Documents required
                documents = scheme.get('documents_required', [])
                if documents:
                    st.markdown("#### 📄 Required Documents:")
                    for doc in documents:
                        st.markdown(f"• {doc}")
                
                # How to apply
                how_to_apply = scheme.get('how_to_apply', {})
                if how_to_apply:
                    st.markdown("#### 📝 How to Apply:")
                    
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        if 'online' in how_to_apply:
                            st.markdown(f"**Online:** [{how_to_apply['online']}]({how_to_apply['online']})")
                        
                        if 'offline' in how_to_apply:
                            st.markdown(f"**Offline:** {how_to_apply['offline']}")
                    
                    with col2:
                        if 'helpline' in how_to_apply:
                            st.markdown(f"**Helpline:** {how_to_apply['helpline']}")
                        
                        if 'process' in how_to_apply:
                            st.markdown(f"**Process:** {how_to_apply['process']}")
                
                # Additional info
                launched_year = scheme.get('launched_year')
                if launched_year:
                    st.markdown(f"**Launched Year:** {launched_year}")
                
                # Action buttons
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    if st.button(f"📋 Save Scheme", key=f"save_{scheme['id']}"):
                        st.success("✅ Scheme saved to your favorites!")
                
                with col2:
                    if st.button(f"📞 Get Help", key=f"help_{scheme['id']}"):
                        st.info("💡 Contact your local agriculture extension officer for assistance with application.")
                
                with col3:
                    if st.button(f"📊 Check Status", key=f"status_{scheme['id']}"):
                        st.info("🔍 Visit the official scheme website to check application status.")
    
    def show_schemes_search(self):
        """Show search and filter interface"""
        st.markdown("### 🔍 Find Relevant Schemes")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            search_term = st.text_input(
                "Search schemes:",
                placeholder="Enter keywords (e.g., insurance, loan, subsidy)"
            )
        
        with col2:
            selected_category = st.selectbox(
                "Filter by category:",
                options=["All Categories"] + list(self.categories.values())
            )
        
        with col3:
            eligibility_filter = st.selectbox(
                "Eligibility:",
                options=["All Schemes", "Highly Eligible", "Moderately Eligible"]
            )
        
        return search_term, selected_category, eligibility_filter
    
    def apply_filters(self, schemes: List[Dict[str, Any]], search_term: str, 
                     category: str, eligibility_filter: str) -> List[Dict[str, Any]]:
        """Apply search and filter criteria to schemes"""
        filtered_schemes = schemes.copy()
        
        # Search filter
        if search_term:
            filtered_schemes = [
                scheme for scheme in filtered_schemes
                if (search_term.lower() in scheme.get('name', '').lower() or
                    search_term.lower() in scheme.get('description', '').lower())
            ]
        
        # Category filter
        if category != "All Categories":
            category_key = [k for k, v in self.categories.items() if v == category]
            if category_key:
                filtered_schemes = [
                    scheme for scheme in filtered_schemes
                    if scheme.get('category') == category_key[0]
                ]
        
        # Eligibility filter
        if eligibility_filter == "Highly Eligible":
            filtered_schemes = [
                scheme for scheme in filtered_schemes
                if scheme.get('eligibility_percentage', 0) >= 80
            ]
        elif eligibility_filter == "Moderately Eligible":
            filtered_schemes = [
                scheme for scheme in filtered_schemes
                if 60 <= scheme.get('eligibility_percentage', 0) < 80
            ]
        
        return filtered_schemes
    
    def show_scheme_statistics(self, schemes: List[Dict[str, Any]]):
        """Show statistics about available schemes"""
        if not schemes:
            return
        
        total_schemes = len(schemes)
        active_schemes = len([s for s in schemes if s.get('status') == 'active'])
        highly_eligible = len([s for s in schemes if s.get('eligibility_percentage', 0) >= 80])
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            ui_utils.show_metric_card(
                "Total Schemes",
                str(total_schemes),
                "Available programs"
            )
        
        with col2:
            ui_utils.show_metric_card(
                "Active Schemes", 
                str(active_schemes),
                "Currently accepting applications"
            )
        
        with col3:
            ui_utils.show_metric_card(
                "High Eligibility",
                str(highly_eligible),
                "Schemes you're highly eligible for"
            )
    
    def show_application_guide(self):
        """Show general application guidance"""
        with st.expander("📚 Application Guide & Tips"):
            st.markdown("""
            ### 💡 Tips for Successful Applications:
            
            **Before Applying:**
            • Ensure you have all required documents ready
            • Check eligibility criteria carefully
            • Keep digital copies of all documents
            • Have a valid bank account with correct details
            
            **During Application:**
            • Fill all forms completely and accurately
            • Double-check personal and bank details
            • Keep application reference numbers safe
            • Take screenshots of successful submissions
            
            **After Application:**
            • Track application status regularly
            • Keep communication channels open
            • Follow up if there are delays
            • Contact helplines for assistance
            
            **Common Documents Needed:**
            • Aadhaar Card (mandatory for most schemes)
            • Bank account details (with IFSC code)
            • Land ownership documents
            • Mobile number (for OTP verification)
            • Passport-size photographs
            
            **Important Notes:**
            • Beware of middlemen demanding money
            • Government schemes are free to apply
            • Use only official websites and channels
            • Keep records of all transactions and communications
            """)
    
    def show_schemes_page(self, farmer_data: Dict[str, Any]):
        """Main government schemes page"""
        ui_utils.show_header(
            "Government Schemes & Subsidies",
            "Discover financial assistance programs for farmers"
        )
        
        # Get schemes based on farmer profile
        eligible_schemes = self.filter_schemes_by_eligibility(farmer_data)
        
        # Statistics
        self.show_scheme_statistics(eligible_schemes)
        
        st.markdown("---")
        
        # Search and filters
        search_term, category_filter, eligibility_filter = self.show_schemes_search()
        
        # Apply filters
        filtered_schemes = self.apply_filters(eligible_schemes, search_term, category_filter, eligibility_filter)
        
        st.markdown("---")
        
        # Display schemes
        if filtered_schemes:
            st.markdown(f"### 📋 Available Schemes ({len(filtered_schemes)} found)")
            
            for scheme in filtered_schemes:
                self.show_scheme_card(scheme)
        
        else:
            if search_term or category_filter != "All Categories" or eligibility_filter != "All Schemes":
                st.info("🔍 No schemes match your search criteria. Try adjusting the filters.")
            else:
                ui_utils.show_empty_state(
                    "📋",
                    "No Schemes Available",
                    "We're working to add more government schemes to help you"
                )
        
        # Application guide
        st.markdown("---")
        self.show_application_guide()
        
        # Additional resources
        st.markdown("### 📞 Need Help?")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.markdown("""
            **📞 Helplines:**
            • Kisan Call Centre: 1800-180-1551
            • PM-KISAN: 155261
            • Crop Insurance: 1800-266-0004
            """)
        
        with col2:
            st.markdown("""
            **🌐 Useful Websites:**
            • [PM-KISAN Portal](https://pmkisan.gov.in/)
            • [Crop Insurance Portal](https://pmfby.gov.in/)
            • [Agriculture Ministry](https://agricoop.gov.in/)
            """)
        
        with col3:
            st.markdown("""
            **🏢 Local Offices:**
            • Agricultural Extension Officer
            • Block Development Office
            • District Collector Office
            • Nearest Bank Branch
            """)

# Global schemes manager instance
schemes_manager = SchemesManager()