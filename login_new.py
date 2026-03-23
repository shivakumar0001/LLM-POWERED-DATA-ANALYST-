import streamlit as st
import pandas as pd
from app_platform.auth.login import login_user
from app_platform.auth.register import register_user
import os
from dotenv import load_dotenv

load_dotenv()

def load_css():
    """Load custom CSS for the new login UI"""
    try:
        with open("styles/style.css", "r") as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)
    except FileNotFoundError:
        st.warning("CSS file not found. Using default styling.")

def show():
    """Display the new Power BI/Tableau style login page"""
    
    # Load custom CSS
    load_css()
    
    # Hide Streamlit default elements
    st.markdown("""
    <style>
    #MainMenu, footer, header, [data-testid="stToolbar"] {
        display: none !important;
    }
    [data-testid="stSidebar"] {
        display: none !important;
    }
    .main .block-container {
        padding: 2rem !important;
        max-width: 800px !important;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Main container
    _, col, _ = st.columns([1, 2, 1])
    
    with col:
        # Header Section
        st.markdown("""
        <div class='app-header'>
            <div class='app-title'>AI Data Analyst</div>
            <div class='app-subtitle'>Enterprise Multi-Agent Analytics Platform</div>
        </div>
        """, unsafe_allow_html=True)
        
        # Social Proof
        st.markdown("""
        <div class='social-proof'>
            Trusted by 1,200+ analysts • 40+ companies
        </div>
        """, unsafe_allow_html=True)
        
        # Dashboard Preview (placeholder)
        try:
            st.image("assets/preview.png", use_container_width=True)
        except:
            st.info("📊 Dashboard Preview")
        
        # Login Card
        st.markdown("<div class='login-card'>", unsafe_allow_html=True)
        
        tab1, tab2 = st.tabs(["🔐 Sign In", "✨ Create Account"])
        
        # Sign In Tab
        with tab1:
            st.markdown("### Continue with")
            
            # OAuth Buttons
            col1, col2, col3 = st.columns(3)
            with col1:
                if st.button("🔵 Google", width='stretch', key="google_login"):
                    st.info("Google OAuth - Configure in .env")
            with col2:
                if st.button("⚫ GitHub", width='stretch', key="github_login"):
                    st.info("GitHub OAuth - Configure in .env")
            with col3:
                if st.button("🟦 Microsoft", width='stretch', key="microsoft_login"):
                    st.info("Microsoft OAuth - Coming soon")
            
            # Divider
            st.markdown("""
            <div class='divider'>
                <span>or sign in with email</span>
            </div>
            """, unsafe_allow_html=True)
            
            # Email Login Form
            with st.form("login_form", clear_on_submit=False):
                email = st.text_input("Email", placeholder="you@company.com")
                password = st.text_input("Password", type="password", placeholder="Enter your password")
                remember = st.checkbox("Remember me")
                
                submitted = st.form_submit_button("Sign In", width='stretch', type="primary")
                
                if submitted:
                    if not email or not password:
                        st.error("⚠️ Please enter both email and password.")
                    else:
                        with st.spinner("Signing in..."):
                            token, result = login_user(email, password)
                        if token == "2fa_required":
                            st.session_state["_2fa_pending_user"] = result
                            st.rerun()
                        elif token:
                            st.session_state["auth_token"] = token
                            st.session_state["current_user"] = result
                            st.success(f"✅ Welcome back, {result['name']}! 👋")
                            st.rerun()
                        else:
                            st.error(f"🔐 Sign in failed: {result}")
            
            # Guest Login
            if st.button("Continue as Guest", width='stretch', key="guest_login"):
                st.session_state["guest"] = True
                st.success("🎉 Welcome, Guest!")
                st.rerun()
            
            # Forgot Password
            st.markdown("""
            <p style='text-align:center; color: #9ca3af;'>
                <a href='#' style='color: #3b82f6;'>Forgot password?</a>
            </p>
            """, unsafe_allow_html=True)
        
        # Create Account Tab
        with tab2:
            st.markdown("### Create your account")
            
            with st.form("reg_form", clear_on_submit=True):
                new_email = st.text_input("Email", placeholder="you@company.com", key="new_email")
                new_password = st.text_input("Password", type="password", placeholder="Min 6 characters", key="new_pass")
                confirm_password = st.text_input("Confirm Password", type="password", placeholder="Repeat password", key="confirm_pass")
                
                agree = st.checkbox("I agree to Terms & Privacy Policy")
                
                submitted_r = st.form_submit_button("Create Account", width='stretch', type="primary")
                
                if submitted_r:
                    if not new_email or not new_password:
                        st.error("⚠️ Please fill in all fields")
                    elif new_password != confirm_password:
                        st.error("🔒 Passwords do not match")
                    elif len(new_password) < 6:
                        st.error("🔒 Password must be at least 6 characters")
                    elif not agree:
                        st.warning("📋 Please accept Terms & Privacy Policy")
                    else:
                        with st.spinner("Creating account..."):
                            token, result = register_user("New User", new_email, new_password)
                        if token:
                            st.success("✅ Account created! Please sign in.")
                        else:
                            st.error(f"❌ Registration failed: {result}")
        
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Footer
        st.markdown("""
        <div class='footer'>
            © 2026 AI Data Analyst Platform • 
            <a href='#' style='color: #9ca3af;'>Privacy</a> • 
            <a href='#' style='color: #9ca3af;'>Terms</a>
        </div>
        """, unsafe_allow_html=True)

if __name__ == "__main__":
    show()
