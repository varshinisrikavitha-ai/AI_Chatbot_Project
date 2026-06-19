"""
Authentication module for user registration and login.
Handles password hashing, validation, and user credential verification.
"""

import bcrypt
import logging
from typing import Tuple, Optional
from utils import validate_email, validate_password, validate_username, log_activity

logger = logging.getLogger(__name__)


class AuthManager:
    """Manages user authentication operations."""
    
    def __init__(self, db):
        """
        Initialize authentication manager.
        
        Args:
            db (Database): Database instance for user operations
        """
        self.db = db
    
    @staticmethod
    def hash_password(password: str) -> str:
        """
        Hash a password using bcrypt.
        
        Args:
            password (str): Plain text password
            
        Returns:
            str: Hashed password
        """
        salt = bcrypt.gensalt(rounds=12)
        hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
        return hashed.decode('utf-8')
    
    @staticmethod
    def verify_password(password: str, password_hash: str) -> bool:
        """
        Verify a password against its hash.
        
        Args:
            password (str): Plain text password to verify
            password_hash (str): Hashed password from database
            
        Returns:
            bool: True if password matches, False otherwise
        """
        return bcrypt.checkpw(password.encode('utf-8'), password_hash.encode('utf-8'))
    
    def register_user(
        self,
        username: str,
        email: str,
        password: str,
        confirm_password: str
    ) -> Tuple[bool, str, Optional[int]]:
        """
        Register a new user with validation.
        
        Args:
            username (str): Desired username
            email (str): User email
            password (str): User password
            confirm_password (str): Password confirmation
            
        Returns:
            tuple: (success: bool, message: str, user_id: int or None)
        """
        # Validate username
        username_valid, username_msg = validate_username(username)
        if not username_valid:
            logger.warning(f"Invalid username format: {username}")
            return False, username_msg, None
        
        # Validate email format
        if not validate_email(email):
            logger.warning(f"Invalid email format: {email}")
            return False, "Invalid email format", None
        
        # Validate password
        password_valid, password_msg = validate_password(password)
        if not password_valid:
            logger.warning(f"Weak password for {email}")
            return False, password_msg, None
        
        # Check password confirmation
        if password != confirm_password:
            logger.warning(f"Password mismatch for {email}")
            return False, "Passwords do not match", None
        
        # Check if user already exists
        if self.db.user_exists(email):
            logger.warning(f"User already exists: {email}")
            return False, "User already exists with this email", None
        
        # Hash password and create user
        try:
            password_hash = self.hash_password(password)
            user_id = self.db.create_user(username, email, password_hash)
            
            if user_id:
                log_activity(user_id, "SIGNUP", f"User registered: {username}")
                logger.info(f"User registered successfully: {email}")
                return True, "User registered successfully! Please login.", user_id
            else:
                return False, "Error creating user in database", None
        except Exception as e:
            logger.error(f"Registration error: {e}")
            return False, f"Registration error: {str(e)}", None
    
    def login_user(self, email: str, password: str) -> Tuple[bool, str, Optional[dict]]:
        """
        Authenticate user with email and password.
        
        Args:
            email (str): User email
            password (str): User password
            
        Returns:
            tuple: (success: bool, message: str, user_data: dict or None)
        """
        # Validate email format
        if not validate_email(email):
            logger.warning(f"Invalid email format during login: {email}")
            return False, "Invalid email format", None
        
        # Fetch user from database
        user = self.db.get_user_by_email(email)
        if not user:
            logger.warning(f"Login attempt with non-existent email: {email}")
            return False, "Invalid email or password", None
        
        # Verify password
        if not self.verify_password(password, user['password_hash']):
            logger.warning(f"Failed login attempt for user: {email}")
            return False, "Invalid email or password", None
        
        # Update last login
        self.db.update_last_login(user['user_id'])
        log_activity(user['user_id'], "LOGIN", f"User logged in: {user['username']}")
        
        logger.info(f"User logged in successfully: {email}")
        
        # Return user data (without password hash)
        user_data = {
            'user_id': user['user_id'],
            'username': user['username'],
            'email': user['email'],
            'created_at': user['created_at']
        }
        
        return True, "Login successful", user_data
    
    def validate_user_session(self, user_id: int) -> bool:
        """
        Validate if a user session is still valid.
        
        Args:
            user_id (int): User ID to validate
            
        Returns:
            bool: True if user exists and is valid, False otherwise
        """
        user = self.db.get_user_by_id(user_id)
        return user is not None
