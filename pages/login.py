"""
Login page for the AI Chatbot application.
Located at: pages/login.py
This page handles user authentication and login.
"""

import streamlit as st
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from db import Database
from auth import AuthManager
import logging

logger = logging.getLogger(__name__)


def apply_custom_css():
    """Apply clean and professional custom CSS."""
    st.markdown("""
        <style>
            /* Hide Streamlit branding */
            #MainMenu {visibility: hidden;}
            footer {visibility: hidden;}
            header {visibility: hidden;}
            
            /* Adjust main container padding */
            .block-container {
                padding-top: 3rem !important;
                padding-bottom: 2rem !important;
            }
            
            /* Style buttons */
            .stButton>button {
                border-radius: 8px !important;
                transition: all 0.3s ease !important;
            }
            .stButton>button:hover {
                transform: translateY(-2px);
                box-shadow: 0 4px 12px rgba(0,0,0,0.1) !important;
                border-color: var(--primary-color) !important;
                color: var(--primary-color) !important;
            }
            
            /* Style inputs */
            .stTextInput>div>div>input {
                border-radius: 8px !important;
            }
        </style>
    """, unsafe_allow_html=True)


def init_db_connection():
    """Initialize database connection."""
    if 'db_connection' not in st.session_state:
        db = Database(
            host=st.secrets.get("mysql_host", "localhost"),
            user=st.secrets.get("mysql_user", "root"),
            password=st.secrets.get("mysql_password", ""),
            database=st.secrets.get("mysql_database", "ai_chatbot_db")
        )
        if db.connect():
            st.session_state.db_connection = db
        else:
            st.error("❌ Failed to connect to database")
            return None
    return st.session_state.db_connection


def login_page():
    """Render login page."""
    st.set_page_config(
        page_title="AI Chatbot - Login",
        page_icon="🔐",
        layout="centered"
    )
    
    # Apply custom styling
    apply_custom_css()
    
    # Initialize database connection
    db = init_db_connection()
    if not db:
        st.stop()
    
    st.title("🤖 AI Chatbot Application")
    st.markdown("---")
    st.subheader("Login to Your Account")
    
    # Check if user is already logged in
    if st.session_state.get('logged_in'):
        st.success("✅ You are already logged in!")
        st.info(f"Welcome, {st.session_state.get('username')}!")
        if st.button("Go to Chat", use_container_width=True):
            st.switch_page("pages/chat.py")
        return
    
    # Login form
    with st.form("login_form", clear_on_submit=True):
        email = st.text_input(
            "📧 Email Address",
            placeholder="your.email@example.com",
            help="Enter your registered email"
        )
        password = st.text_input(
            "🔑 Password",
            type="password",
            placeholder="Enter your password",
            help="Enter your password"
        )
        
        col1, col2 = st.columns(2)
        with col1:
            submitted = st.form_submit_button(
                "🔓 Login",
                use_container_width=True,
                type="primary"
            )
        with col2:
            signup_button = st.form_submit_button(
                "📝 Sign Up",
                use_container_width=True
            )
        
        if submitted:
            if not email or not password:
                st.error("⚠️ Please enter both email and password")
            else:
                with st.spinner("🔄 Authenticating..."):
                    auth_manager = AuthManager(db)
                    success, message, user_data = auth_manager.login_user(email, password)
                    
                    if success:
                        st.success(f"✅ {message}")
                        st.session_state.logged_in = True
                        st.session_state.user_id = user_data['user_id']
                        st.session_state.username = user_data['username']
                        st.session_state.email = user_data['email']
                        st.session_state.current_session_id = None
                        logger.info(f"User logged in: {email}")
                        st.rerun()
                    else:
                        st.error(f"❌ {message}")
                        logger.warning(f"Failed login attempt: {email}")
        
        if signup_button:
            st.switch_page("pages/signup.py")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: gray; font-size: 12px;'>
    AI Chatbot Application v1.0 | Secure Authentication | 
    <a href='#'>Privacy Policy</a> | <a href='#'>Terms of Service</a>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    # Initialize session state
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    
    if st.session_state.logged_in:
        st.switch_page("pages/chat.py")
    else:
        login_page()
