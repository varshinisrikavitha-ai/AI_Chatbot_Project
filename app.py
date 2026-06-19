"""
Main entry point for the AI Chatbot application.
File: app.py (or use streamlit run app.py to start the app)

This module initializes the Streamlit app and handles routing to different pages
based on user authentication status.
"""

import streamlit as st
import sys
from pathlib import Path

# Add current directory to path for imports
sys.path.append(str(Path(__file__).parent))

from db import Database
import logging

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('chatbot.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)


def init_session_state():
    """Initialize all session state variables."""
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    
    if 'user_id' not in st.session_state:
        st.session_state.user_id = None
    
    if 'username' not in st.session_state:
        st.session_state.username = None
    
    if 'email' not in st.session_state:
        st.session_state.email = None
    
    if 'current_session_id' not in st.session_state:
        st.session_state.current_session_id = None
    
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    
    if 'document_context' not in st.session_state:
        st.session_state.document_context = ""
    
    logger.info("Session state initialized")


def main():
    """Main entry point for the application."""
    
    # Configure page
    st.set_page_config(
        page_title="AI Chatbot - Home",
        page_icon="🤖",
        layout="centered",
        initial_sidebar_state="collapsed"
    )
    
    # Initialize session state
    init_session_state()
    
    # Route based on authentication
    if st.session_state.logged_in:
        # User is logged in, go to chat
        st.switch_page("pages/chat.py")
    else:
        # User is not logged in, go to login
        st.switch_page("pages/login.py")


if __name__ == "__main__":
    main()