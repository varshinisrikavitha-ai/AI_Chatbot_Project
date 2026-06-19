-- ============================================================================
-- AI Chatbot Application - MySQL Database Schema
-- Database Name: ai_chatbot_db
-- ============================================================================

-- Create database
CREATE DATABASE IF NOT EXISTS ai_chatbot_db;
USE ai_chatbot_db;

-- ============================================================================
-- Table: users
-- Purpose: Store user account information
-- ============================================================================
CREATE TABLE IF NOT EXISTS users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50) NOT NULL UNIQUE,
    email VARCHAR(100) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP NULL,
    is_active BOOLEAN DEFAULT TRUE,
    INDEX idx_email (email),
    INDEX idx_username (username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- Table: chat_sessions
-- Purpose: Store individual chat sessions for each user
-- Relationship: One user can have multiple chat sessions
-- ============================================================================
CREATE TABLE IF NOT EXISTS chat_sessions (
    session_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    session_name VARCHAR(200) NOT NULL DEFAULT 'Chat Session',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    is_archived BOOLEAN DEFAULT FALSE,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- Table: chat_messages
-- Purpose: Store all messages (user and AI) in chat sessions
-- Relationship: One session can have multiple messages
-- ============================================================================
CREATE TABLE IF NOT EXISTS chat_messages (
    message_id INT AUTO_INCREMENT PRIMARY KEY,
    session_id INT NOT NULL,
    user_id INT NOT NULL,
    message_type ENUM('user', 'ai') NOT NULL,
    content LONGTEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (session_id) REFERENCES chat_sessions(session_id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_session_id (session_id),
    INDEX idx_user_id (user_id),
    INDEX idx_message_type (message_type),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- Table: conversation_logs (Optional - for analytics)
-- Purpose: Store conversation metadata and statistics
-- ============================================================================
CREATE TABLE IF NOT EXISTS conversation_logs (
    log_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    session_id INT NOT NULL,
    total_messages INT DEFAULT 0,
    user_message_count INT DEFAULT 0,
    ai_response_count INT DEFAULT 0,
    session_duration_minutes INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (session_id) REFERENCES chat_sessions(session_id) ON DELETE CASCADE,
    INDEX idx_user_id (user_id),
    INDEX idx_session_id (session_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- Table: activity_logs (For audit and monitoring)
-- Purpose: Store user activity logs for security and audit purposes
-- ============================================================================
CREATE TABLE IF NOT EXISTS activity_logs (
    activity_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    activity_type VARCHAR(50) NOT NULL,
    activity_details TEXT,
    ip_address VARCHAR(45),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE SET NULL,
    INDEX idx_user_id (user_id),
    INDEX idx_activity_type (activity_type),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- ============================================================================
-- Sample Data (Optional - for testing)
-- ============================================================================

-- Insert sample user (password: Password@123 hashed with bcrypt)
-- INSERT INTO users (username, email, password_hash) VALUES 
-- ('demo_user', 'demo@example.com', '$2b$12$...hashed_password...');

-- ============================================================================
-- Database Schema Explanation
-- ============================================================================
/*
SCHEMA RELATIONSHIPS:
1. users → chat_sessions: One-to-Many
   - Each user can create multiple chat sessions
   - Foreign key: chat_sessions.user_id references users.user_id

2. chat_sessions → chat_messages: One-to-Many
   - Each session contains multiple messages (user and AI)
   - Foreign key: chat_messages.session_id references chat_sessions.session_id

3. users → chat_messages: One-to-Many
   - Messages are associated with the user who sent them
   - Foreign key: chat_messages.user_id references users.user_id

4. chat_sessions → conversation_logs: One-to-One (optional)
   - Each session can have one log entry for statistics
   - Foreign key: conversation_logs.session_id references chat_sessions.session_id

5. users → activity_logs: One-to-Many
   - Each user can have multiple activity log entries
   - Foreign key: activity_logs.user_id references users.user_id

KEY FEATURES:
- ON DELETE CASCADE: Automatically delete related records when parent is deleted
- Indexes on frequently queried columns for performance
- UTF8MB4 charset for unicode support (emojis, special characters)
- TIMESTAMP fields for audit trails
- ENUM for message_type to restrict values (better performance, data integrity)
- LONGTEXT for chat messages to handle large content
*/
