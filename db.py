"""
Database connectivity and operations module.
Handles all interactions with MySQL database including:
- User management
- Chat sessions
- Chat messages
- Connection management and error handling
"""

import mysql.connector
from mysql.connector import Error
import logging
from typing import Optional, List, Dict, Tuple

logger = logging.getLogger(__name__)


class Database:
    """Database connection and operation handler."""
    
    def __init__(self, host: str, user: str, password: str, database: str):
        """
        Initialize database connection parameters.
        
        Args:
            host (str): MySQL server host
            user (str): MySQL user
            password (str): MySQL password
            database (str): Database name
        """
        self.host = host
        self.user = user
        self.password = password
        self.database = database
        self.connection = None
        self.cursor = None
    
    def connect(self) -> bool:
        """
        Establish connection to MySQL database.
        
        Returns:
            bool: True if connection successful, False otherwise
        """
        try:
            self.connection = mysql.connector.connect(
                host=self.host,
                user=self.user,
                password=self.password,
                database=self.database,
                autocommit=True  # Auto-commit for consistency
            )
            self.cursor = self.connection.cursor(dictionary=True)
            logger.info("Database connection established successfully")
            return True
        except Error as e:
            logger.error(f"Database connection error: {e}")
            return False
    
    def disconnect(self) -> bool:
        """
        Close database connection.
        
        Returns:
            bool: True if disconnection successful, False otherwise
        """
        try:
            if self.connection and self.connection.is_connected():
                self.cursor.close()
                self.connection.close()
                logger.info("Database connection closed")
                return True
        except Error as e:
            logger.error(f"Error closing connection: {e}")
            return False
    
    def execute_query(self, query: str, params: Tuple = ()) -> bool:
        """
        Execute a non-SELECT query (INSERT, UPDATE, DELETE).
        
        Args:
            query (str): SQL query to execute
            params (tuple): Query parameters for parameterized queries
            
        Returns:
            bool: True if execution successful, False otherwise
        """
        try:
            self.cursor.execute(query, params)
            self.connection.commit()
            logger.info(f"Query executed: {query[:50]}...")
            return True
        except Error as e:
            logger.error(f"Query execution error: {e}")
            self.connection.rollback()
            return False
    
    def fetch_one(self, query: str, params: Tuple = ()) -> Optional[Dict]:
        """
        Fetch a single record from database.
        
        Args:
            query (str): SQL SELECT query
            params (tuple): Query parameters
            
        Returns:
            dict: Single record as dictionary, None if not found
        """
        try:
            self.cursor.execute(query, params)
            result = self.cursor.fetchone()
            return result
        except Error as e:
            logger.error(f"Fetch error: {e}")
            return None
    
    def fetch_all(self, query: str, params: Tuple = ()) -> List[Dict]:
        """
        Fetch multiple records from database.
        
        Args:
            query (str): SQL SELECT query
            params (tuple): Query parameters
            
        Returns:
            list: List of records as dictionaries
        """
        try:
            self.cursor.execute(query, params)
            results = self.cursor.fetchall()
            return results if results else []
        except Error as e:
            logger.error(f"Fetch error: {e}")
            return []
    
    # USER MANAGEMENT METHODS
    
    def user_exists(self, email: str) -> bool:
        """Check if user exists by email."""
        query = "SELECT user_id FROM users WHERE email = %s"
        result = self.fetch_one(query, (email,))
        return result is not None
    
    def create_user(self, username: str, email: str, password_hash: str) -> Optional[int]:
        """
        Create a new user in the database.
        
        Args:
            username (str): User's username
            email (str): User's email
            password_hash (str): Hashed password
            
        Returns:
            int: User ID if successful, None otherwise
        """
        query = """
            INSERT INTO users (username, email, password_hash, created_at)
            VALUES (%s, %s, %s, NOW())
        """
        if self.execute_query(query, (username, email, password_hash)):
            # Fetch and return the newly created user's ID
            return self.fetch_one(
                "SELECT user_id FROM users WHERE email = %s",
                (email,)
            )['user_id']
        return None
    
    def get_user_by_email(self, email: str) -> Optional[Dict]:
        """Get user record by email."""
        query = "SELECT * FROM users WHERE email = %s"
        return self.fetch_one(query, (email,))
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict]:
        """Get user record by user ID."""
        query = "SELECT * FROM users WHERE user_id = %s"
        return self.fetch_one(query, (user_id,))
    
    def update_last_login(self, user_id: int) -> bool:
        """Update user's last login timestamp."""
        query = "UPDATE users SET last_login = NOW() WHERE user_id = %s"
        return self.execute_query(query, (user_id,))
    
    # CHAT SESSION METHODS
    
    def create_chat_session(self, user_id: int, session_name: str = "New Chat") -> Optional[int]:
        """
        Create a new chat session for a user.
        
        Args:
            user_id (int): User ID
            session_name (str): Name for the session
            
        Returns:
            int: Session ID if successful, None otherwise
        """
        query = """
            INSERT INTO chat_sessions (user_id, session_name, created_at)
            VALUES (%s, %s, NOW())
        """
        if self.execute_query(query, (user_id, session_name)):
            result = self.fetch_one(
                "SELECT session_id FROM chat_sessions WHERE user_id = %s ORDER BY created_at DESC LIMIT 1",
                (user_id,)
            )
            return result['session_id'] if result else None
        return None
    
    def get_user_sessions(self, user_id: int) -> List[Dict]:
        """Get all chat sessions for a user."""
        query = """
            SELECT * FROM chat_sessions
            WHERE user_id = %s
            ORDER BY created_at DESC
        """
        return self.fetch_all(query, (user_id,))
    
    def get_session_by_id(self, session_id: int) -> Optional[Dict]:
        """Get a specific chat session."""
        query = "SELECT * FROM chat_sessions WHERE session_id = %s"
        return self.fetch_one(query, (session_id,))
    
    def update_session_name(self, session_id: int, new_name: str) -> bool:
        """Update chat session name."""
        query = "UPDATE chat_sessions SET session_name = %s WHERE session_id = %s"
        return self.execute_query(query, (new_name, session_id))
    
    def delete_chat_session(self, session_id: int) -> bool:
        """Delete a chat session and all its messages."""
        try:
            # Delete all messages in the session first
            delete_messages = "DELETE FROM chat_messages WHERE session_id = %s"
            self.execute_query(delete_messages, (session_id,))
            
            # Delete the session
            delete_session = "DELETE FROM chat_sessions WHERE session_id = %s"
            return self.execute_query(delete_session, (session_id,))
        except Error as e:
            logger.error(f"Error deleting session: {e}")
            return False
    
    # CHAT MESSAGE METHODS
    
    def save_message(
        self,
        session_id: int,
        user_id: int,
        message_type: str,
        content: str
    ) -> Optional[int]:
        """
        Save a chat message to database.
        
        Args:
            session_id (int): Chat session ID
            user_id (int): User ID
            message_type (str): Type of message ('user' or 'ai')
            content (str): Message content
            
        Returns:
            int: Message ID if successful, None otherwise
        """
        query = """
            INSERT INTO chat_messages (session_id, user_id, message_type, content, created_at)
            VALUES (%s, %s, %s, %s, NOW())
        """
        if self.execute_query(query, (session_id, user_id, message_type, content)):
            result = self.fetch_one(
                "SELECT message_id FROM chat_messages WHERE session_id = %s ORDER BY created_at DESC LIMIT 1",
                (session_id,)
            )
            return result['message_id'] if result else None
        return None
    
    def get_session_messages(self, session_id: int) -> List[Dict]:
        """
        Get all messages in a chat session.
        
        Args:
            session_id (int): Chat session ID
            
        Returns:
            list: List of messages ordered by creation time
        """
        query = """
            SELECT * FROM chat_messages
            WHERE session_id = %s
            ORDER BY created_at ASC
        """
        return self.fetch_all(query, (session_id,))
    
    def get_message_count(self, session_id: int) -> int:
        """Get the number of messages in a session."""
        query = "SELECT COUNT(*) as count FROM chat_messages WHERE session_id = %s"
        result = self.fetch_one(query, (session_id,))
        return result['count'] if result else 0
    
    def clear_session_messages(self, session_id: int) -> bool:
        """Clear all messages from a session."""
        query = "DELETE FROM chat_messages WHERE session_id = %s"
        return self.execute_query(query, (session_id,))
    
    # STATISTICS AND REPORTING METHODS
    
    def get_user_message_count(self, user_id: int, session_id: int = None) -> int:
        """Get count of messages sent by user in a session or overall."""
        if session_id:
            query = """
                SELECT COUNT(*) as count FROM chat_messages
                WHERE user_id = %s AND session_id = %s AND message_type = 'user'
            """
            result = self.fetch_one(query, (user_id, session_id))
        else:
            query = """
                SELECT COUNT(*) as count FROM chat_messages
                WHERE user_id = %s AND message_type = 'user'
            """
            result = self.fetch_one(query, (user_id,))
        return result['count'] if result else 0
    
    def get_session_stats(self, session_id: int) -> Optional[Dict]:
        """Get statistics for a chat session."""
        query = """
            SELECT
                COUNT(*) as total_messages,
                SUM(CASE WHEN message_type = 'user' THEN 1 ELSE 0 END) as user_messages,
                SUM(CASE WHEN message_type = 'ai' THEN 1 ELSE 0 END) as ai_messages
            FROM chat_messages
            WHERE session_id = %s
        """
        return self.fetch_one(query, (session_id,))
