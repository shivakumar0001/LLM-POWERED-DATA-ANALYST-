import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Set page config
st.set_page_config(
    page_title="Dashboard",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Check if user is authenticated or guest
if "guest" not in st.session_state and "current_user" not in st.session_state:
    st.error("🔐 Please login to access the dashboard")
    st.stop()

# Header
st.markdown("""
# 📊 Dashboard
Welcome to your AI Data Analyst Dashboard
""")

if "guest" in st.session_state:
    st.info("🎉 You are using guest mode. Some features may be limited.")
    
    # Sample dashboard for guest users
    st.markdown("## 📈 Sample Analytics")
    
    # Create sample data
    sample_data = pd.DataFrame({
        'Month': ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun'],
        'Sales': [1000, 1200, 1100, 1400, 1300, 1600],
        'Users': [100, 120, 115, 140, 135, 160]
    })
    
    # Charts
    col1, col2 = st.columns(2)
    
    with col1:
        fig = px.line(sample_data, x='Month', y='Sales', title='Sales Trend')
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        fig = px.bar(sample_data, x='Month', y='Users', title='User Growth')
        st.plotly_chart(fig, use_container_width=True)
    
    # Sample metrics
    st.markdown("## 📊 Key Metrics")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total Sales", "$7,600", "+12%")
    with col2:
        st.metric("Active Users", "770", "+8%")
    with col3:
        st.metric("Conversion Rate", "3.2%", "+0.5%")
    with col4:
        st.metric("Avg. Order Value", "$98.70", "+$5.30")
    
    st.info("💡 To unlock all features, please create an account or sign in.")

else:
    # Full dashboard for authenticated users
    user = st.session_state.get("current_user", {})
    st.success(f"Welcome back, {user.get('name', 'User')}! 👋")
    
    # Full dashboard content would go here
    st.markdown("## 🚀 Your Analytics Dashboard")
    st.info("Full dashboard features are available for authenticated users.")

# Sidebar navigation
st.sidebar.markdown("## Navigation")
if st.sidebar.button("🏠 Home"):
    st.rerun()
if st.sidebar.button("📤 Upload Data"):
    st.info("Data upload feature coming soon!")
if st.sidebar.button("🤖 AI Chat"):
    st.info("AI Chat feature coming soon!")
if st.sidebar.button("⚙️ Settings"):
    st.info("Settings feature coming soon!")

if st.sidebar.button("🚪 Sign Out"):
    # Clear session
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    st.success("👋 Signed out successfully!")
    st.rerun()
