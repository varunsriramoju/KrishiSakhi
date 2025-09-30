# Placeholder for logs.py
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta, date
from typing import Dict, List, Any, Optional, Tuple
import calendar
from config import config
from utils.db_utils import db_manager
from utils.ui_utils import ui_utils
from utils.translations import translator

class ActivityLogger:
    """Farm activity logging and management system"""
    
    def __init__(self):
        self.activity_types = {
            "🌱 Planting": "planting",
            "💧 Irrigation": "irrigation", 
            "🧪 Fertilizing": "fertilizing",
            "🌿 Weeding": "weeding",
            "🐛 Pest Control": "pest_control",
            "💊 Disease Treatment": "disease_treatment",
            "🌾 Harvesting": "harvesting",
            "🚜 Soil Preparation": "soil_preparation",
            "✂️ Pruning": "pruning",
            "🔄 Other": "other"
        }
        
        # Common crops for quick selection
        self.common_crops = [
            "Rice", "Wheat", "Maize", "Cotton", "Sugarcane", 
            "Soybean", "Bajra", "Jowar", "Barley", "Groundnut",
            "Sunflower", "Mustard", "Potato", "Onion", "Tomato",
            "Chili", "Brinjal", "Okra", "Cucumber", "Other"
        ]
    
    def show_add_activity_form(self, farmer_data: Dict[str, Any]) -> bool:
        """Show form to add new farm activity"""
        st.markdown("### ➕ Log New Activity")
        
        with st.form("add_activity_form", clear_on_submit=True):
            # Basic activity details
            col1, col2 = st.columns(2)
            
            with col1:
                activity_type_display = st.selectbox(
                    "Activity Type *",
                    options=list(self.activity_types.keys()),
                    help="Select the type of farm activity"
                )
                activity_type = self.activity_types[activity_type_display]
                
                activity_date = st.date_input(
                    "Activity Date *",
                    value=datetime.now().date(),
                    max_value=datetime.now().date(),
                    help="When did you perform this activity?"
                )
                
                # Crop selection with farmer's crops as defaults
                farmer_crops = farmer_data.get('crop_types', [])
                if farmer_crops:
                    crop_options = farmer_crops + [crop for crop in self.common_crops if crop not in farmer_crops]
                else:
                    crop_options = self.common_crops
                
                crop_name = st.selectbox(
                    "Crop/Plant",
                    options=crop_options,
                    help="Which crop was involved in this activity?"
                )
            
            with col2:
                area = st.number_input(
                    "Area Covered (acres)",
                    min_value=0.0,
                    max_value=float(farmer_data.get('farm_size', 100)),
                    value=0.0,
                    step=0.1,
                    help="Area covered by this activity"
                )
                
                cost = st.number_input(
                    "Cost Incurred (₹)",
                    min_value=0.0,
                    value=0.0,
                    step=1.0,
                    help="Total cost for this activity"
                )
                
                weather_conditions = st.selectbox(
                    "Weather Conditions",
                    options=["Sunny", "Cloudy", "Rainy", "Windy", "Foggy", "Other"],
                    help="Weather during the activity"
                )
            
            # Activity description
            description = st.text_area(
                "Activity Description *",
                placeholder="Describe what you did, materials used, observations, etc.",
                height=100,
                help="Detailed description of the activity"
            )
            
            # Additional notes
            notes = st.text_area(
                "Additional Notes",
                placeholder="Any observations, issues faced, or future plans...",
                height=80,
                help="Optional additional information"
            )
            
            # Submit button
            col1, col2, col3 = st.columns([1, 2, 1])
            with col2:
                submitted = st.form_submit_button("📝 Log Activity", use_container_width=True)
            
            if submitted:
                # Validation
                if not description.strip():
                    st.error("Please provide an activity description")
                    return False
                
                # Prepare activity data
                activity_data = {
                    'activity_type': activity_type,
                    'activity_date': activity_date.isoformat(),
                    'description': description.strip(),
                    'crop_name': crop_name if crop_name != "Other" else "",
                    'area': area,
                    'cost': cost,
                    'notes': notes.strip(),
                    'weather_conditions': weather_conditions
                }
                
                # Save to database
                farmer_id = farmer_data.get('id')
                if farmer_id:
                    success = db_manager.add_activity_log(farmer_id, activity_data)
                    
                    if success:
                        st.success("✅ Activity logged successfully!")
                        st.balloons()
                        return True
                    else:
                        st.error("❌ Failed to log activity. Please try again.")
                else:
                    st.error("❌ User not found. Please log in again.")
                
                return False
    
    def show_activities_table(self, activities: List[Dict[str, Any]]):
        """Display activities in a formatted table"""
        if not activities:
            ui_utils.show_empty_state(
                "📝", 
                "No Activities Logged Yet", 
                "Start logging your daily farm activities to track your progress",
                "Use the form above to add your first activity"
            )
            return
        
        # Prepare data for table
        table_data = []
        for activity in activities:
            table_data.append({
                "Date": ui_utils.format_date(activity['activity_date'], "short"),
                "Activity": activity['activity_type'].replace('_', ' ').title(),
                "Crop": activity.get('crop_name', 'N/A'),
                "Area (acres)": f"{activity.get('area', 0):.1f}" if activity.get('area', 0) > 0 else "N/A",
                "Cost (₹)": ui_utils.format_currency(activity.get('cost', 0)) if activity.get('cost', 0) > 0 else "N/A",
                "Weather": activity.get('weather_conditions', 'N/A'),
                "Description": activity.get('description', '')[:50] + "..." if len(activity.get('description', '')) > 50 else activity.get('description', '')
            })
        
        df = pd.DataFrame(table_data)
        
        # Display with search and filter
        st.markdown("### 📊 Activities Overview")
        
        # Filters
        col1, col2, col3 = st.columns(3)
        
        with col1:
            # Activity type filter
            activity_types = ["All"] + list(set([act['activity_type'].replace('_', ' ').title() for act in activities]))
            selected_activity = st.selectbox("Filter by Activity:", activity_types)
        
        with col2:
            # Crop filter
            crops = ["All"] + list(set([act.get('crop_name', 'N/A') for act in activities if act.get('crop_name')]))
            selected_crop = st.selectbox("Filter by Crop:", crops)
        
        with col3:
            # Date range
            date_range = st.selectbox(
                "Time Period:",
                ["All Time", "Last 7 Days", "Last 30 Days", "Last 3 Months"]
            )
        
        # Apply filters
        filtered_df = df.copy()
        
        if selected_activity != "All":
            filtered_df = filtered_df[filtered_df['Activity'] == selected_activity]
        
        if selected_crop != "All":
            filtered_df = filtered_df[filtered_df['Crop'] == selected_crop]
        
        # Date filtering (simplified for display purposes)
        if date_range != "All Time":
            st.info(f"Showing {date_range.lower()} data")
        
        # Display table
        if not filtered_df.empty:
            st.dataframe(
                filtered_df,
                use_container_width=True,
                hide_index=True,
                height=400
            )
            
            # Download option
            csv_data = filtered_df.to_csv(index=False)
            st.download_button(
                label="📥 Download as CSV",
                data=csv_data,
                file_name=f"farm_activities_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )
        else:
            st.info("No activities match the selected filters")
    
    def show_activity_analytics(self, activities: List[Dict[str, Any]]):
        """Show analytics and insights from activities"""
        if not activities:
            return
        
        st.markdown("### 📈 Activity Analytics")
        
        # Prepare data for analytics
        df = pd.DataFrame(activities)
        df['activity_date'] = pd.to_datetime(df['activity_date'])
        df['cost'] = pd.to_numeric(df['cost'], errors='coerce').fillna(0)
        df['area'] = pd.to_numeric(df['area'], errors='coerce').fillna(0)
        
        # Summary metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total_activities = len(activities)
            ui_utils.show_metric_card(
                "Total Activities", 
                str(total_activities),
                f"Last 30 days"
            )
        
        with col2:
            total_cost = df['cost'].sum()
            ui_utils.show_metric_card(
                "Total Investment", 
                ui_utils.format_currency(total_cost),
                "All activities"
            )
        
        with col3:
            total_area = df['area'].sum()
            ui_utils.show_metric_card(
                "Area Covered", 
                f"{total_area:.1f} acres",
                "Cumulative"
            )
        
        with col4:
            unique_crops = df['crop_name'].nunique()
            ui_utils.show_metric_card(
                "Crops Managed", 
                str(unique_crops),
                "Different crops"
            )
        
        st.markdown("---")
        
        # Charts
        col1, col2 = st.columns(2)
        
        with col1:
            # Activity type distribution
            activity_counts = df['activity_type'].value_counts()
            activity_counts.index = [act.replace('_', ' ').title() for act in activity_counts.index]
            
            fig_activities = px.pie(
                values=activity_counts.values,
                names=activity_counts.index,
                title="📊 Activity Distribution",
                color_discrete_sequence=px.colors.qualitative.Set3
            )
            fig_activities.update_layout(height=400)
            st.plotly_chart(fig_activities, use_container_width=True)
        
        with col2:
            # Monthly cost trends
            if len(df) > 1:
                df_monthly = df.groupby(df['activity_date'].dt.to_period('M'))['cost'].sum().reset_index()
                df_monthly['activity_date'] = df_monthly['activity_date'].astype(str)
                
                fig_cost = px.line(
                    df_monthly,
                    x='activity_date',
                    y='cost',
                    title="💰 Monthly Investment Trend",
                    markers=True
                )
                fig_cost.update_layout(height=400)
                fig_cost.update_yaxes(title="Cost (₹)")
                fig_cost.update_xaxes(title="Month")
                st.plotly_chart(fig_cost, use_container_width=True)
            else:
                st.info("Need more data points for trend analysis")
        
        # Crop-wise analysis
        if not df.empty and df['crop_name'].notna().any():
            st.markdown("#### 🌾 Crop-wise Activity Summary")
            
            crop_summary = df.groupby('crop_name').agg({
                'activity_type': 'count',
                'cost': 'sum',
                'area': 'sum'
            }).round(2)
            
            crop_summary.columns = ['Activities', 'Total Cost (₹)', 'Area (acres)']
            crop_summary = crop_summary.sort_values('Activities', ascending=False)
            
            st.dataframe(crop_summary, use_container_width=True)
    
    def show_activity_calendar(self, activities: List[Dict[str, Any]]):
        """Show calendar view of activities"""
        if not activities:
            return
        
        st.markdown("### 📅 Activity Calendar")
        
        # Date selection
        col1, col2 = st.columns(2)
        
        with col1:
            selected_year = st.selectbox(
                "Year:",
                options=range(datetime.now().year - 2, datetime.now().year + 1),
                index=2  # Current year
            )
        
        with col2:
            selected_month = st.selectbox(
                "Month:",
                options=range(1, 13),
                format_func=lambda x: calendar.month_name[x],
                index=datetime.now().month - 1
            )
        
        # Filter activities for selected month
        month_activities = []
        for activity in activities:
            activity_date = datetime.fromisoformat(activity['activity_date'])
            if activity_date.year == selected_year and activity_date.month == selected_month:
                month_activities.append(activity)
        
        if month_activities:
            # Group by date
            activities_by_date = {}
            for activity in month_activities:
                activity_date = datetime.fromisoformat(activity['activity_date']).date()
                if activity_date not in activities_by_date:
                    activities_by_date[activity_date] = []
                activities_by_date[activity_date].append(activity)
            
            # Display calendar-like view
            st.markdown(f"#### {calendar.month_name[selected_month]} {selected_year}")
            
            # Get calendar matrix
            cal = calendar.monthcalendar(selected_year, selected_month)
            
            # Create calendar display
            for week in cal:
                cols = st.columns(7)
                for i, day in enumerate(week):
                    with cols[i]:
                        if day == 0:
                            st.markdown("")  # Empty cell
                        else:
                            day_date = date(selected_year, selected_month, day)
                            day_activities = activities_by_date.get(day_date, [])
                            
                            if day_activities:
                                # Show day with activities
                                activity_count = len(day_activities)
                                st.markdown(
                                    f"""
                                    <div style="background: #e8f5e8; padding: 0.5rem; border-radius: 5px; text-align: center; margin-bottom: 0.5rem;">
                                        <strong>{day}</strong><br>
                                        <small>{activity_count} activities</small>
                                    </div>
                                    """,
                                    unsafe_allow_html=True
                                )
                                
                                # Show activity details in expander
                                with st.expander(f"Day {day} Details"):
                                    for activity in day_activities:
                                        st.markdown(f"• **{activity['activity_type'].replace('_', ' ').title()}** - {activity.get('crop_name', 'N/A')}")
                            else:
                                # Empty day
                                st.markdown(
                                    f"""
                                    <div style="padding: 0.5rem; text-align: center; color: #999;">
                                        {day}
                                    </div>
                                    """,
                                    unsafe_allow_html=True
                                )
        else:
            st.info(f"No activities recorded for {calendar.month_name[selected_month]} {selected_year}")
    
    def show_activity_insights(self, activities: List[Dict[str, Any]], farmer_data: Dict[str, Any]):
        """Show insights and recommendations based on activity patterns"""
        if len(activities) < 5:  # Need minimum activities for insights
            return
        
        st.markdown("### 💡 Activity Insights & Recommendations")
        
        df = pd.DataFrame(activities)
        df['activity_date'] = pd.to_datetime(df['activity_date'])
        df['cost'] = pd.to_numeric(df['cost'], errors='coerce').fillna(0)
        
        insights = []
        
        # Cost analysis
        avg_daily_cost = df['cost'].mean()
        if avg_daily_cost > 1000:
            insights.append({
                "type": "cost",
                "title": "💰 High Daily Investment",
                "message": f"Your average activity cost is ₹{avg_daily_cost:.0f}. Consider budget optimization.",
                "recommendation": "Look for bulk purchasing opportunities and cost-effective alternatives."
            })
        
        # Activity frequency
        activity_counts = df['activity_type'].value_counts()
        most_common = activity_counts.index[0]
        if activity_counts.iloc[0] > len(activities) * 0.4:
            insights.append({
                "type": "frequency",
                "title": f"🔄 Frequent {most_common.replace('_', ' ').title()}",
                "message": f"You're doing {most_common} activities very frequently ({activity_counts.iloc[0]} times).",
                "recommendation": "Consider if this activity can be optimized or scheduled more efficiently."
            })
        
        # Seasonal patterns
        current_month = datetime.now().month
        month_activities = df[df['activity_date'].dt.month == current_month]
        if len(month_activities) > 0:
            insights.append({
                "type": "seasonal",
                "title": f"📅 {calendar.month_name[current_month]} Activity Pattern",
                "message": f"You've logged {len(month_activities)} activities this month.",
                "recommendation": "This is good record-keeping! Continue tracking for better farm management."
            })
        
        # Display insights
        if insights:
            for insight in insights:
                st.markdown(
                    f"""
                    <div style="background: white; padding: 1.5rem; border-radius: 10px; 
                                box-shadow: 0 2px 4px rgba(0,0,0,0.1); margin: 1rem 0;
                                border-left: 4px solid #2E8B57;">
                        <h4 style="color: #2E8B57; margin: 0 0 0.5rem 0;">{insight['title']}</h4>
                        <p style="margin: 0 0 1rem 0; color: #666;">{insight['message']}</p>
                        <p style="margin: 0; color: #333; font-weight: 500;">💡 {insight['recommendation']}</p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
        else:
            st.info("Keep logging activities to get personalized insights!")
    
    def show_logs_page(self, farmer_data: Dict[str, Any]):
        """Main activity logs page interface"""
        ui_utils.show_header(
            translator.get_text("activity_log"), 
            translator.get_text("farming_advice")
        )
        
        # Tabs for different views
        tab1, tab2, tab3, tab4 = st.tabs([translator.get_text("log_activity"), translator.get_text("view_activities"), translator.get_text("analytics"), translator.get_text("calendar")])
        
        with tab1:
            # Add new activity form
            self.show_add_activity_form(farmer_data)
        
        with tab2:
            # Get activities from database
            farmer_id = farmer_data.get('id')
            if farmer_id:
                activities = db_manager.get_activity_logs(farmer_id, limit=100)
                self.show_activities_table(activities)
            else:
                st.error("Please log in to view activities")
        
        with tab3:
            # Analytics view
            farmer_id = farmer_data.get('id')
            if farmer_id:
                activities = db_manager.get_activity_logs(farmer_id, limit=100)
                if activities:
                    self.show_activity_analytics(activities)
                    
                    st.markdown("---")
                    self.show_activity_insights(activities, farmer_data)
                else:
                    ui_utils.show_empty_state(
                        "📈", 
                        "No Analytics Available", 
                        "Log some activities to see analytics and insights"
                    )
        
        with tab4:
            # Calendar view
            farmer_id = farmer_data.get('id')
            if farmer_id:
                activities = db_manager.get_activity_logs(farmer_id, limit=200)
                self.show_activity_calendar(activities)

# Global activity logger instance
activity_logger = ActivityLogger()