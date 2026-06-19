"""
Sign Up page for the AI Chatbot application.
Located at: pages/signup.py
This page handles new user registration.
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


def signup_page():
    """Render sign up page."""
    st.set_page_config(
        page_title="AI Chatbot - Sign Up",
        page_icon="📝",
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
    st.subheader("Create Your Account")
    
    # Check if user is already logged in
    if st.session_state.get('logged_in'):
        st.success("✅ You are already logged in!")
        if st.button("Go to Chat", use_container_width=True):
            st.switch_page("pages/chat.py")
        return
    
    # Registration form
    with st.form("signup_form", clear_on_submit=True):
        username = st.text_input(
            "👤 Username",
            placeholder="Choose a username",
            help="3-50 characters, alphanumeric and underscores only"
        )
        
        email = st.text_input(
            "📧 Email Address",
            placeholder="your.email@example.com",
            help="We'll use this to log you in"
        )
        
        password = st.text_input(
            "🔑 Password",
            type="password",
            placeholder="Create a strong password",
            help="At least 8 characters with uppercase, lowercase, and numbers"
        )
        
        confirm_password = st.text_input(
            "🔑 Confirm Password",
            type="password",
            placeholder="Re-enter your password",
            help="Must match the password above"
        )
        
        # Password requirements info
        with st.expander("📋 Password Requirements"):
            st.markdown("""
            Your password must contain:
            - ✓ At least 8 characters
            - ✓ At least one uppercase letter (A-Z)
            - ✓ At least one lowercase letter (a-z)
            - ✓ At least one digit (0-9)
            
            Example: MyPassword123
            """)
        
        # Terms and conditions
        agree_terms = st.checkbox(
            "I agree to the Terms of Service and Privacy Policy",
            help="You must agree to continue"
        )
        
        col1, col2 = st.columns(2)
        with col1:
            submitted = st.form_submit_button(
                "✅ Create Account",
                use_container_width=True,
                type="primary"
            )
        with col2:
            back_button = st.form_submit_button(
                "🔙 Back to Login",
                use_container_width=True
            )
        
        if submitted:
            # Validation
            if not all([username, email, password, confirm_password]):
                st.error("⚠️ Please fill in all fields")
            elif not agree_terms:
                st.error("⚠️ You must agree to the Terms of Service")
            else:
                with st.spinner("⏳ Creating your account..."):
                    auth_manager = AuthManager(db)
                    success, message, user_id = auth_manager.register_user(
                        username, email, password, confirm_password
                    )
                    
                    if success:
                        st.success(f"✅ {message}")
                        st.info("👉 Redirecting you to login page...")
                        st.session_state.show_login_message = True
                        logger.info(f"New user registered: {email}")
                        import time
                        time.sleep(2)
                        st.switch_page("pages/login.py")
                    else:
                        st.error(f"❌ {message}")
                        logger.warning(f"Registration failed for {email}: {message}")
        
        if back_button:
            st.switch_page("pages/login.py")
    
    # Additional information
    st.markdown("---")
    st.markdown("""
    <div style='background-color: #f0f2f6; padding: 15px; border-radius: 5px; margin-top: 20px;'>
    <strong>🔒 Security & Privacy:</strong>
    <ul>
    <li>Your password is encrypted using bcrypt hashing</li>
    <li>Never stored in plain text</li>
    <li>Your chat history is private and only accessible to you</li>
    <li>We do not sell or share your personal information</li>
    </ul>
    </div>
    """, unsafe_allow_html=True)
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style='text-align: center; color: gray; font-size: 12px;'>
    Already have an account? <a href='#'>Login here</a>
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    # Initialize session state
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    
    if st.session_state.logged_in:
        st.switch_page("pages/chat.py")
    else:
        signup_page()
