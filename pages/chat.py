"""
Main Chat page for the AI Chatbot application.
Located at: pages/chat.py (or app.py if using as main entry point)
This page handles the main chatbot interface and message interaction.
"""

import streamlit as st
import sys
from pathlib import Path
from datetime import datetime

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from db import Database
from gpt_service import OllamaService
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
                max-width: 900px !important;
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
            
            /* Gemini-style greeting */
            .gemini-greeting {
                text-align: center; 
                margin-top: 15vh; 
                margin-bottom: 5vh;
            }
            .gemini-greeting h1 {
                font-size: 3.5rem; 
                background: -webkit-linear-gradient(74deg, #4285f4 0, #9b72cb 9%, #d96570 20%, #d96570 24%, #9b72cb 35%, #4285f4 44%, #9b72cb 50%, #d96570 56%, #f39237 75%, #f39237 100%);
                -webkit-background-clip: text; 
                -webkit-text-fill-color: transparent;
                margin-bottom: 0.5rem;
                font-weight: 500;
            }
            .gemini-greeting h2 {
                color: #c4c7c5; 
                font-weight: 400;
                font-size: 3.5rem;
                margin-top: 0;
            }
            
            /* Style popover icons to look like Gemini toolbar buttons */
            [data-testid="stPopover"] > button {
                border: none !important;
                background-color: transparent !important;
                box-shadow: none !important;
                padding: 0.5rem !important;
                margin-top: 0.1rem;
                display: flex !important;
                justify-content: center !important;
                align-items: center !important;
                border-radius: 50% !important;
            }
            [data-testid="stPopover"] > button:hover {
                background-color: rgba(0,0,0,0.05) !important;
            }
            
            /* Hide the dropdown arrow from popover buttons */
            [data-testid="stPopover"] > button svg {
                display: none !important;
            }
            /* Ensure the icon text is perfectly centered */
            [data-testid="stPopover"] > button div {
                margin: 0 !important;
                padding: 0 !important;
                width: auto !important;
                justify-content: center !important;
            }
            
            /* Gemini-style chat input adjustments */
            .stChatInputContainer {
                border-radius: 24px !important;
            }
            [data-testid="stChatInput"] {
                background-color: var(--secondary-background-color) !important;
                border-radius: 32px !important;
                border: none !important;
            }
            
            /* Gemini style User Message (Right-aligned, gray bubble, no avatar) */
            [data-testid="stChatMessage"]:has(div:contains("👤")) {
                flex-direction: row-reverse;
                background-color: transparent !important;
            }
            [data-testid="stChatMessage"]:has(div:contains("👤")) [data-testid="stChatMessageContent"] {
                background-color: var(--secondary-background-color);
                border-radius: 24px;
                padding: 12px 20px;
                width: fit-content;
                flex-grow: 0;
            }
            [data-testid="stChatMessage"]:has(div:contains("👤")) [data-testid="stChatAvatar"] {
                display: none;
            }
            
            /* Assistant message styling */
            [data-testid="stChatMessage"]:has(div:contains("✨")) {
                background-color: transparent !important;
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


def init_ai_service():
    """Initialize OpenRouter service."""
    if 'ai_service' not in st.session_state:
        service = OllamaService(
            api_key=st.secrets.get("openrouter_api_key", ""),
            base_url=st.secrets.get("openrouter_base_url", "https://openrouter.ai/api/v1"),
            model=st.secrets.get("openrouter_model", "openai/gpt-4o-mini"),
            app_name=st.secrets.get("openrouter_app_name", "AI Chatbot")
        )
        st.session_state.ai_service = service
    return st.session_state.ai_service


def check_authentication():
    """Check if user is authenticated."""
    if not st.session_state.get('logged_in'):
        st.warning("⚠️ Please log in first")
        if st.button("Go to Login"):
            st.switch_page("pages/login.py")
        st.stop()


def init_chat_session(db):
    """Initialize or get current chat session."""
    if st.session_state.get('current_session_id') is None:
        # Create new session
        user_id = st.session_state.get('user_id')
        session_name = f"Chat on {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        session_id = db.create_chat_session(user_id, session_name)
        st.session_state.current_session_id = session_id
        logger.info(f"New chat session created: {session_id}")
    
    return st.session_state.current_session_id


def format_message_for_context(messages):
    """Format messages for context in Ollama."""
    formatted = []
    for msg in messages:
        formatted.append({
            'message_type': msg.get('message_type', 'user'),
            'content': msg.get('content', '')
        })
    return formatted


def chat_page():
    """Render main chat page."""
    st.set_page_config(
        page_title="AI Chatbot - Chat",
        page_icon="🤖",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Apply custom styling
    apply_custom_css()
    
    # Check authentication
    check_authentication()
    
    # Initialize connections
    db = init_db_connection()
    if not db:
        st.stop()
    
    ai_service = init_ai_service()
    
    # Initialize chat session
    session_id = init_chat_session(db)
    
    # --- CHAT HEADER WITH THREE DOTS ---
    session_info = db.get_session_by_id(session_id)
    header_col1, header_col2 = st.columns([0.92, 0.08])
    
    with header_col1:
        if session_info:
            st.subheader(session_info['session_name'])
    
    with header_col2:
        with st.popover("⋮", help="Chat Options"):
            # 1. Rename Option
            st.markdown("**Rename Chat**")
            new_name = st.text_input("Enter new name:", value=session_info['session_name'] if session_info else "New Chat", key="rename_input")
            if st.button("Save Name", use_container_width=True):
                if db.update_session_name(session_id, new_name):
                    st.success("Renamed!")
                    st.rerun()
            
            st.divider()
            
            # 2. Download Option
            st.markdown("**Download Chat**")
            chat_content = ""
            for msg in st.session_state.messages:
                role = "User" if msg['message_type'] == 'user' else "AI"
                chat_content += f"{role}: {msg['content']}\n\n"
            
            st.download_button(
                label="📥 Download as .txt",
                data=chat_content,
                file_name=f"chat_export_{session_id}.txt",
                mime="text/plain",
                use_container_width=True
            )
            
            st.divider()
            
            # 3. Delete Option
            st.markdown("**Delete Chat**")
            if st.button("🗑️ Delete Permanently", use_container_width=True, type="primary"):
                if db.delete_chat_session(session_id):
                    st.session_state.current_session_id = None
                    st.session_state.messages = []
                    st.rerun()
    
    # Sidebar for controls
    with st.sidebar:
        # User info
        username = st.session_state.get('username', 'User')
        email = st.session_state.get('email', '')
        st.write(f"👤 **{username}**")
        st.caption(email)
        st.divider()
        
        # --- NEW CHAT BUTTON ---
        if st.button("➕ New Chat", use_container_width=True, type="primary"):
            st.session_state.current_session_id = None
            st.session_state.messages = []
            st.session_state.document_context = ""
            st.rerun()
            
        st.divider()
        
        # Recent Chats List (Clean Sidebar)
        user_id = st.session_state.get('user_id')
        sessions = db.get_user_sessions(user_id)
        
        if sessions:
            for session in sessions:
                display_name = session['session_name']
                if len(display_name) > 28:
                    display_name = display_name[:25] + "..."
                
                is_current = session['session_id'] == st.session_state.current_session_id
                
                if st.button(
                    f"💬 {display_name}", 
                    key=f"sid_hist_{session['session_id']}", 
                    use_container_width=True,
                    type="secondary" if not is_current else "primary"
                ):
                    st.session_state.current_session_id = session['session_id']
                    st.session_state.messages = db.get_session_messages(session['session_id'])
                    st.session_state.document_context = ""
                    st.rerun()
        else:
            st.caption("No recent chats")
        
        st.divider()
        
        # Personalization & Multilingual
        st.subheader("⚙️ Personalization")
        response_language = st.selectbox(
            "🌐 Response Language",
            ["Auto-Detect", "English", "Tamil", "Hindi", "Spanish", "French", "German"],
            index=0
        )
        
        st.divider()
        
        # Logout
        if st.button("🚪 Logout", use_container_width=True, type="secondary"):
            st.session_state.logged_in = False
            st.session_state.user_id = None
            st.session_state.username = None
            st.session_state.email = None
            st.session_state.current_session_id = None
            st.session_state.messages = []
            st.session_state.document_context = ""
            logger.info(f"User {username} logged out")
            st.switch_page("pages/login.py")
    
    # Initialize messages in session state
    if 'messages' not in st.session_state:
        # Load previous messages from database
        previous_messages = db.get_session_messages(session_id)
        st.session_state.messages = previous_messages
    
    # Initialize toggle states
    if 'auto_submit' not in st.session_state:
        st.session_state.auto_submit = None
    if 'attachment_key' not in st.session_state:
        st.session_state.attachment_key = 0
    if 'document_context' not in st.session_state:
        st.session_state.document_context = ""

    # Create a container for messages to render them above the input field
    messages_container = st.container()

    # User input and icons inline
    c2, col_input = st.columns([1, 12]) 
    
    uploaded_file = None
    web_link = None
    
    with c2:
        if st.session_state.auto_submit:
            st.button("✨", disabled=True, use_container_width=True)
        else:
            with st.popover("✨", help="Quick Actions", use_container_width=True):
                if st.button("🎓 Explain Topic", use_container_width=True):
                    st.session_state.auto_submit = "Explain the concept of Artificial Intelligence in simple terms."
                    st.rerun()
                if st.button("🐛 Debug Code", use_container_width=True):
                    st.session_state.auto_submit = "What are the best practices for debugging Python code?"
                    st.rerun()
                if st.button("✍️ Write Content", use_container_width=True):
                    st.session_state.auto_submit = "Write a short, engaging article about the future of technology."
                    st.rerun()
                if st.button("🤔 Ask Questions", use_container_width=True):
                    st.session_state.auto_submit = "What is the difference between Machine Learning and Deep Learning?"
                    st.rerun()

    with col_input:
        user_input = st.chat_input("Type your message here...", key="chat_input")
    
    # Process user input
    actual_input = user_input or st.session_state.auto_submit
    
    with messages_container:
        if actual_input:
            # Clear UI toggles on send
            st.session_state.auto_submit = None
            
            # Add user message to display
            user_id = st.session_state.get('user_id')
            
            # Clear previous document context if new attachments are provided
            if uploaded_file or web_link:
                st.session_state.document_context = ""
            
            # Incorporate attachments into user input
            full_input = actual_input
            if uploaded_file:
                try:
                    if uploaded_file.name.endswith('.pdf'):
                        import PyPDF2
                        import io
                        pdf_reader = PyPDF2.PdfReader(io.BytesIO(uploaded_file.getvalue()))
                        file_content = "".join([page.extract_text() + "\n" for page in pdf_reader.pages])
                    else:
                        file_content = uploaded_file.getvalue().decode('utf-8')
                    
                    st.session_state.document_context += f"Document '{uploaded_file.name}':\n{file_content}\n\n"
                    display_content = file_content[:500] + ("..." if len(file_content) > 500 else "")
                    full_input += f"\n\n<details><summary>📎 <b>Attached File: {uploaded_file.name}</b></summary>\n\n```text\n{display_content}\n```\n</details>"
                except Exception as e:
                    st.error(f"⚠️ Error reading file: {e} (If uploading a PDF, ensure PyPDF2 is installed)")
            
            if web_link:
                try:
                    import requests
                    from bs4 import BeautifulSoup
                    
                    if not web_link.startswith(('http://', 'https://')):
                        web_link = 'https://' + web_link
                        
                    response = requests.get(web_link, timeout=5)
                    soup = BeautifulSoup(response.text, 'html.parser')
                    page_text = soup.get_text(separator=' ', strip=True)[:5000] # Limit to 5000 chars
                    
                    st.session_state.document_context += f"Web content from '{web_link}':\n{page_text}\n\n"
                    display_content = page_text[:500] + ("..." if len(page_text) > 500 else "")
                    full_input += f"\n\n<details><summary>🌐 <b>Web Content: {web_link}</b></summary>\n\n```text\n{display_content}\n```\n</details>"
                except Exception as e:
                    full_input += f"\n\n🔗 **Reference Link:** {web_link}\n*(Note: Could not fetch page content: {str(e)})*"

            # Apply Personalization
            if response_language != "Auto-Detect":
                full_input += f"\n\n<details><summary>⚙️ <b>System Instructions Applied</b></summary>\n\nPlease respond entirely in {response_language}.\n</details>"

            # Display older messages first
            for msg in st.session_state.messages:
                if msg.get('message_type') == 'user':
                    with st.chat_message("user", avatar="👤"):
                        st.markdown(msg.get('content', ''), unsafe_allow_html=True)
                else:
                    with st.chat_message("assistant", avatar="✨"):
                        st.markdown(msg.get('content', ''), unsafe_allow_html=True)

            # Display NEW user message immediately at the bottom
            with st.chat_message("user", avatar="👤"):
                st.markdown(full_input, unsafe_allow_html=True)
                
            # Clear attachments after successfully processing them
            if uploaded_file or web_link:
                st.session_state.attachment_key += 1

            # Placeholder for NEW assistant message
            assistant_placeholder = st.chat_message("assistant", avatar="✨")

            # Save user message to database
            db.save_message(session_id, user_id, 'user', full_input)
            
            # Reload messages from database
            st.session_state.messages = db.get_session_messages(session_id)
            
            logger.info(f"User {user_id} sent message in session {session_id}")
            
            # Generate AI response
            try:
                with st.spinner("🤔 AI is thinking..."):
                    # Prepare context from previous messages
                    chat_context = format_message_for_context(st.session_state.messages[:-1])
                    
                    prompt_to_send = full_input
                    # Include document context for Q&A if available
                    if st.session_state.get('document_context'):
                        prompt_to_send = f"Reference Context:\n{st.session_state.document_context}\n\nUser Query: {full_input}"
                    
                    # Create prompt with context
                    full_prompt = ai_service.create_chat_prompt(prompt_to_send, chat_context)
                    
                    # Display AI response with typing effect (Streaming)
                    with assistant_placeholder:
                        message_placeholder = st.empty()
                        ai_response = ""
                        try:
                            # Try streaming if available for that classic typing effect
                            for chunk in ai_service.generate_response_stream(full_prompt):
                                if chunk:
                                    ai_response += chunk
                                    message_placeholder.markdown(ai_response + "▌")
                            message_placeholder.markdown(ai_response)
                        except (AttributeError, NotImplementedError):
                            # Fallback to standard generation if streaming isn't fully supported
                            ai_response = ai_service.generate_response(full_prompt)
                            if ai_response:
                                message_placeholder.markdown(ai_response)
                                
                    if ai_response:
                        db.save_message(session_id, user_id, 'ai', ai_response)
                        st.session_state.messages = db.get_session_messages(session_id)
                        logger.info(f"AI response generated for session {session_id}")
                    else:
                        st.error("❌ Failed to generate response. Check your API key and model name.")
            
            except Exception as e:
                st.error(f"❌ Error: {str(e)}")
                logger.error(f"Error generating response: {e}")
            
            st.rerun()

        else:
            # Display greeting if no messages
            if not st.session_state.messages:
                st.markdown(f"""
                    <div class="gemini-greeting">
                        <h1>Hello, {st.session_state.get('username', 'User')}</h1>
                        <h2>How can I help you today?</h2>
                    </div>
                """, unsafe_allow_html=True)
            else:
                # Display chat messages in chronological order (newest at the bottom)
                for msg in st.session_state.messages:
                    if msg.get('message_type') == 'user':
                        with st.chat_message("user", avatar="👤"):
                            st.markdown(msg.get('content', ''), unsafe_allow_html=True)
                    else:
                        with st.chat_message("assistant", avatar="✨"):
                            st.markdown(msg.get('content', ''), unsafe_allow_html=True)


if __name__ == "__main__":
    # Initialize session state
    if 'logged_in' not in st.session_state:
        st.session_state.logged_in = False
    
    if 'messages' not in st.session_state:
        st.session_state.messages = []
    
    if not st.session_state.logged_in:
        st.switch_page("pages/login.py")
    else:
        chat_page()