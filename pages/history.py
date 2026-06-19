"""
Chat History page for the AI Chatbot application.
Located at: pages/history.py
This page displays previous chat sessions and messages.
"""

import streamlit as st
import sys
from pathlib import Path
from datetime import datetime

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from db import Database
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
                padding-top: 2rem !important;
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
            
            /* Style inputs and selectboxes */
            .stTextInput>div>div>input, .stSelectbox>div>div>div {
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


def check_authentication():
    """Check if user is authenticated."""
    if not st.session_state.get('logged_in'):
        st.warning("⚠️ Please log in first")
        if st.button("Go to Login"):
            st.switch_page("pages/login.py")
        st.stop()


def history_page():
    """Render chat history page."""
    st.set_page_config(
        page_title="AI Chatbot - Chat History",
        page_icon="📚",
        layout="wide"
    )
    
    # Apply custom styling
    apply_custom_css()
    
    # Check authentication
    check_authentication()
    
    # Initialize database connection
    db = init_db_connection()
    if not db:
        st.stop()
    
    st.title("📚 Chat History")
    st.markdown("---")
    
    user_id = st.session_state.get('user_id')
    
    # Get user sessions
    with st.spinner("⏳ Loading your chat sessions..."):
        sessions = db.get_user_sessions(user_id)
    
    if not sessions:
        st.info("📭 No chat sessions found. Start a new conversation!")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🤖 Go to Chat", use_container_width=True):
                st.switch_page("pages/chat.py")
        return
    
    # Session selection tabs
    st.subheader("📋 Your Chat Sessions")
    
    # Create tabs for different views
    tab1, tab2 = st.tabs(["All Sessions", "Session Details"])
    
    with tab1:
        # Display all sessions in a nice format
        for session in sessions:
            col1, col2, col3 = st.columns([3, 1, 1])
            
            with col1:
                session_name = session['session_name']
                created_at = session['created_at']
                
                # Get message count for this session
                message_count = db.get_message_count(session['session_id'])
                
                st.write(f"### 💬 {session_name}")
                st.write(f"Created: {created_at} | Messages: {message_count}")
            
            with col2:
                if st.button(
                    "📖 View",
                    key=f"view_{session['session_id']}",
                    use_container_width=True
                ):
                    st.session_state.current_session_id = session['session_id']
                    st.session_state.messages = db.get_session_messages(session['session_id'])
                    st.session_state.document_context = ""
                    st.switch_page("pages/chat.py")
            
            with col3:
                if st.button(
                    "🗑️ Delete",
                    key=f"delete_{session['session_id']}",
                    use_container_width=True
                ):
                    if db.delete_chat_session(session['session_id']):
                        st.success("✅ Session deleted")
                        logger.info(f"Session {session['session_id']} deleted by user {user_id}")
                        st.rerun()
                    else:
                        st.error("❌ Failed to delete session")
            
            st.divider()
    
    with tab2:
        st.subheader("📄 View Session Details")
        
        # Select a session to view
        session_options = {s['session_name']: s['session_id'] for s in sessions}
        selected_session_name = st.selectbox(
            "Select a session to view:",
            list(session_options.keys())
        )
        
        selected_session_id = session_options[selected_session_name]
        session_obj = db.get_session_by_id(selected_session_id)
        
        if session_obj:
            # Display session info
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Session Name", session_obj['session_name'])
            
            with col2:
                st.metric("Created", str(session_obj['created_at']))
            
            with col3:
                message_count = db.get_message_count(selected_session_id)
                st.metric("Total Messages", int(message_count) if message_count else 0)
            
            # Get session statistics
            stats = db.get_session_stats(selected_session_id)
            if stats:
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("User Messages", int(stats['user_messages']) if stats['user_messages'] else 0)
                with col2:
                    st.metric("AI Responses", int(stats['ai_messages']) if stats['ai_messages'] else 0)
                with col3:
                    st.metric("Total Messages", int(stats['total_messages']) if stats['total_messages'] else 0)
            
            st.divider()
            
            # Display messages
            st.subheader("💬 Conversation")
            
            messages = db.get_session_messages(selected_session_id)
            
            if messages:
                for msg in messages:
                    if msg['message_type'] == 'user':
                        with st.chat_message("user"):
                            st.write(msg['content'])
                            st.caption(f"Sent: {msg['created_at']}")
                    else:
                        with st.chat_message("assistant"):
                            st.write(msg['content'])
                            st.caption(f"Received: {msg['created_at']}")
            else:
                st.info("📭 No messages in this session")
            
            # Export option
            st.divider()
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("📥 Export as Text", use_container_width=True):
                    export_text = f"Chat Session: {session_obj['session_name']}\n"
                    export_text += f"Created: {session_obj['created_at']}\n"
                    export_text += "=" * 50 + "\n\n"
                    
                    for msg in messages:
                        sender = "You" if msg['message_type'] == 'user' else "AI"
                        export_text += f"{sender}: {msg['content']}\n\n"
                    
                    st.download_button(
                        label="Download Text File",
                        data=export_text,
                        file_name=f"chat_{selected_session_id}.txt",
                        mime="text/plain"
                    )
            
            with col2:
                if st.button("🔄 Rename Session", use_container_width=True):
                    new_name = st.text_input("New session name:", value=session_obj['session_name'])
                    if st.button("💾 Save"):
                        if db.update_session_name(selected_session_id, new_name):
                            st.success("✅ Session renamed")
                            st.rerun()
            
            with col3:
                if st.button("🚀 Continue Chat", use_container_width=True):
                    st.session_state.current_session_id = selected_session_id
                    st.session_state.messages = db.get_session_messages(selected_session_id)
                    st.session_state.document_context = ""
                    st.switch_page("pages/chat.py")
    
    # Navigation
    st.markdown("---")
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🤖 Go to Chat", use_container_width=True):
            st.switch_page("pages/chat.py")
    
    with col2:
        if st.button("👤 Profile", use_container_width=True):
            st.switch_page("pages/chat.py")
    
    with col3:
        if st.button("🚪 Logout", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.user_id = None
            st.session_state.username = None
            st.session_state.email = None
            st.switch_page("pages/login.py")


if __name__ == "__main__":
    # Initialize session state
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    
    if not st.session_state.logged_in:
        st.switch_page("pages/login.py")
    else:
        history_page()
