import streamlit as st
import bcrypt
from db import run_query

def hash_password(password):
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(password, hashed):
    try:
        # Ensure inputs are strings before encoding
        if not password or not hashed:
            return False
        return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
    except Exception:
        # Catch ValueError (invalid salt), TypeError, or other bcrypt errors
        return False

def ensure_admin_initialized():
    """
    Checks if admin exists. 
    If admin exists, it verifies if 'admin123' works. 
    If 'admin123' fails (wrong password or invalid hash in DB), it resets the password to 'admin123'.
    """
    admin = run_query("SELECT * FROM users WHERE username = 'admin'", fetch_one=True)
    default_pass = 'admin123'
    
    if not admin:
        # Create admin if missing
        hashed = hash_password(default_pass)
        run_query(
            "INSERT INTO users (username, password_hash, full_name, email, role, is_active) VALUES (%s, %s, %s, %s, 'ADMIN', TRUE)",
            ('admin', hashed, 'System Admin', 'admin@grants.com'),
            commit=True
        )
    else:
        # Check if the current stored hash is valid for 'admin123'
        # If verify_password returns False (either due to mismatch or invalid salt crash), we reset it.
        if not verify_password(default_pass, admin['password_hash']):
            new_hash = hash_password(default_pass)
            run_query("UPDATE users SET password_hash=%s WHERE id=%s", (new_hash, admin['id']), commit=True)

def login_user(username, password):
    user = run_query("SELECT * FROM users WHERE username = %s", (username,), fetch_one=True)
    if user and verify_password(password, user['password_hash']):
        if not user['is_active']:
            return "Account is deactivated. Contact Admin."
        
        st.session_state['logged_in'] = True
        st.session_state['user_id'] = user['id']
        st.session_state['username'] = user['username']
        st.session_state['role'] = user['role']
        st.session_state['dept_id'] = user['department_id']
        st.rerun()
        return True
    return "Invalid username or password"

def register_researcher(username, password, full_name, email, phone, dept_id):
    hashed = hash_password(password)
    try:
        run_query(
            """INSERT INTO users (username, password_hash, full_name, email, phone, role, department_id) 
               VALUES (%s, %s, %s, %s, %s, 'RESEARCHER', %s)""",
            (username, hashed, full_name, email, phone, dept_id),
            commit=True
        )
        return True
    except Exception as e:
        return False

def update_profile(user_id, full_name, email, phone, new_password=None):
    query = "UPDATE users SET full_name=%s, email=%s, phone=%s"
    params = [full_name, email, phone]
    
    if new_password:
        hashed = hash_password(new_password)
        query += ", password_hash=%s"
        params.append(hashed)
    
    query += " WHERE id=%s"
    params.append(user_id)
    
    return run_query(query, tuple(params), commit=True)