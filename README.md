# 🤖 AI-Powered Chatbot Application

A production-ready conversational AI application built using **Python, Streamlit, MySQL, and OpenRouter**. The chatbot leverages the **GPT-4o Mini** model through OpenRouter to provide intelligent, context-aware responses. It includes secure user authentication, persistent chat history, multilingual support, session management, and a modern Gemini-inspired interface.

---

## ✨ Features

### Core Features

* ✅ User Registration and Login
* ✅ Secure Password Hashing using bcrypt
* ✅ Multiple Chat Sessions
* ✅ Persistent Chat History
* ✅ GPT-4o Mini Integration through OpenRouter
* ✅ Streaming AI Responses
* ✅ Session Rename and Delete
* ✅ Download Chat as Text File
* ✅ Multilingual Response Support
* ✅ Gemini-Style User Interface
* ✅ Sidebar Chat Management
* ✅ Quick Action Prompts
* ✅ User Logout Functionality

---

## 🛠 Technical Stack

| Component       | Technology             |
| --------------- | ---------------------- |
| Frontend        | Streamlit              |
| Backend         | Python 3.11+           |
| Database        | MySQL                  |
| Authentication  | bcrypt                 |
| AI Provider     | OpenRouter             |
| AI Model        | GPT-4o Mini            |
| Database Driver | mysql-connector-python |

---

## 📁 Project Structure

AI_Chatbot_Project/

├── app.py

├── auth.py

├── db.py

├── gpt_service.py

├── utils.py

├── schema.sql

├── requirements.txt

├── README.md

├── .streamlit/

│   └── secrets.toml

└── pages/

    ├── login.py

    ├── signup.py

    ├── chat.py

    └── history.py

---

## 📦 Prerequisites

Before running the application, ensure the following are installed:

### Python

* Python 3.11 or later

Check version:

python --version

### MySQL Server

* MySQL 5.7 or higher
* MySQL service should be running.

### OpenRouter Account

* Create an account at OpenRouter.
* Generate an API Key.

---

## 🚀 Setup Instructions

### Step 1: Clone the Project

git clone <repository-url>

cd AI_Chatbot_Project

### Step 2: Create Virtual Environment

Windows:

python -m venv venv

venv\Scripts\activate

macOS/Linux:

python3 -m venv venv

source venv/bin/activate

### Step 3: Install Dependencies

pip install -r requirements.txt

---

## 🗄 Database Configuration

Login to MySQL:

mysql -u root -p

Create database:

CREATE DATABASE ai_chatbot_db;

USE ai_chatbot_db;

Execute schema.sql.

Verify tables:

SHOW TABLES;

Expected Tables:

* users
* chat_sessions
* chat_messages
* activity_logs

---

## 🔐 Streamlit Secrets Configuration

Create:

.streamlit/secrets.toml

Add:

mysql_host = "localhost"

mysql_user = "root"

mysql_password = "your_password"

mysql_database = "ai_chatbot_db"

openrouter_api_key = "your_api_key"

openrouter_base_url = "https://openrouter.ai/api/v1"

openrouter_model = "openai/gpt-4o-mini"

openrouter_app_name = "AI Chatbot"

---

## ▶️ Running the Application

Ensure:

* MySQL is running.
* OpenRouter API Key is configured.

Run:

streamlit run app.py

Application URL:

http://localhost:8501

---

## 👤 User Guide

### Registration

Users can create an account by providing:

* Username
* Email Address
* Password
* Confirm Password

Password Requirements:

* Minimum 8 characters
* One uppercase letter
* One lowercase letter
* One digit

---

### Login

Users can login using:

* Registered Email
* Password

Successful login redirects to the Chat Interface.

---

### Chat Features

Users can:

* Start conversations.
* Receive AI-generated responses.
* Continue conversations with context awareness.
* Create multiple chat sessions.
* Rename sessions.
* Delete sessions.
* Download conversations as text files.

---

### Quick Actions

Predefined prompts include:

* Explain Topic
* Debug Code
* Write Content
* Ask Questions

---

## 🏗 Architecture

User

↓

Streamlit Frontend

↓

Authentication Module

↓

MySQL Database

↓

OpenRouter API

↓

GPT-4o Mini

---

## 🗃 Database Schema

### users

* user_id (Primary Key)
* username
* email
* password_hash
* created_at
* last_login

### chat_sessions

* session_id
* user_id
* session_name
* created_at

### chat_messages

* message_id
* session_id
* user_id
* message_type
* content
* created_at

### activity_logs

* activity_id
* user_id
* activity_type
* created_at

---

## 🧪 Testing Checklist

### Authentication

* User Registration
* User Login
* Invalid Login Prevention
* Logout Functionality

### Chat Features

* Send Message
* Receive AI Response
* Save Messages
* Context Awareness
* Create New Session
* Switch Sessions
* Rename Session
* Delete Session
* Download Chat

### Database

* User Data Storage
* Session Storage
* Message Persistence
* Activity Logging

### OpenRouter

* API Key Validation
* GPT-4o Mini Response Generation
* Streaming Responses
* Error Handling

---

## 🐛 Troubleshooting

### Database Connection Failed

Check:

* MySQL service status.
* Database credentials.
* Database existence.

---

### OpenRouter Authentication Failed

Verify:

* API key is correct.
* Internet connection is active.
* Model name is:

openai/gpt-4o-mini

---

### Module Not Found

Run:

pip install -r requirements.txt

---

## 🔐 Security Features

* bcrypt Password Hashing
* Secure User Authentication
* Session Validation
* User-Specific Chat Access
* Parameterized SQL Queries
* Activity Logging

---

## 🚀 Deployment

Install dependencies:

pip install -r requirements.txt

Configure:

.streamlit/secrets.toml

Run:

streamlit run app.py

---

## 📚 Future Enhancements

* Voice Input Support
* Theme Customization
* Admin Dashboard
* Chat Search Functionality
* User Profile Settings
* Cloud Deployment

---

## 👩‍💻 Internship Project Information

Project Title:

AI-Powered Chatbot Application

Developed Using:

* Python
* Streamlit
* MySQL
* OpenRouter
* GPT-4o Mini

Developed As Part Of:

Airtel Digital Internship Project

---

## 📄 License

This project is intended for educational and internship purposes.

---

**Version:** 1.0.0

**Status:** Production Ready ✅
