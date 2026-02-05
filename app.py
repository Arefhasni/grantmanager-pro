import streamlit as st
from auth import login_user, register_researcher, ensure_admin_initialized
from db import get_departments, run_query
from modules.researcher import researcher_dashboard
from modules.hod import hod_dashboard
from modules.reviewer import reviewer_dashboard
from modules.admin import admin_dashboard

# Streamlit Page Config
st.set_page_config(page_title="MMU Research Grant Management System", layout="wide")

# Initialize Session State
if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False
if 'role' not in st.session_state:
    st.session_state['role'] = None

def ensure_departments_initialized():
    """Ensures specific departments exist and removes others."""
    new_depts = [
        'Creative Multimedia',
        'Information Technology',
        'Mechanical Engineering',
        'Electrical Engineering',
        'Electronic Engineering'
    ]
    
    # 1. Add new departments
    for dept in new_depts:
        run_query("INSERT IGNORE INTO departments (name) VALUES (%s)", (dept,), commit=True)

    # 2. Remove departments not in the list (Optional cleanup to match request strictly)
    # Warning: This sets users in old departments to department_id = NULL
    placeholders = ', '.join(['%s'] * len(new_depts))
    query = f"DELETE FROM departments WHERE name NOT IN ({placeholders})"
    run_query(query, tuple(new_depts), commit=True)

def main():
    # Self-healing: Ensure admin exists and has correct password
    ensure_admin_initialized()
    # Self-healing: Ensure new departments exist and old ones are removed
    ensure_departments_initialized()

    if not st.session_state['logged_in']:
        st.title("MMU Research Grant Management System")
        
        # Use Tabs instead of Sidebar for Auth
        tab1, tab2 = st.tabs(["Login", "Register (Researcher)"])
        
        with tab1:
            st.subheader("System Login")
            with st.form("login_form"):
                username = st.text_input("Username")
                password = st.text_input("Password", type="password")
                submit_login = st.form_submit_button("Login")
                
                if submit_login:
                    result = login_user(username, password)
                    if result == True:
                        st.success("Logged in successfully")
                    else:
                        st.error(result)
        
        with tab2:
            st.subheader("Researcher Registration")
            with st.form("register_form"):
                new_username = st.text_input("Username")
                new_password = st.text_input("Password", type="password")
                full_name = st.text_input("Full Name")
                email = st.text_input("Email")
                phone = st.text_input("Phone Number")
                
                depts = get_departments()
                # Filter to only show the relevant departments if desired, 
                # or show all found in DB. Here we show all active in DB.
                dept_map = {d['name']: d['id'] for d in depts} if depts else {}
                dept_name = st.selectbox("Department", list(dept_map.keys()))
                
                submit_register = st.form_submit_button("Register")
                
                if submit_register:
                    if new_username and new_password and full_name and email:
                        if register_researcher(new_username, new_password, full_name, email, phone, dept_map[dept_name]):
                            st.success("Registration successful! Please switch to the Login tab.")
                        else:
                            st.error("Registration failed. Username may already exist.")
                    else:
                        st.warning("Please fill all required fields.")
                    
    else:
        # User is logged in, show Sidebar with Logout
        st.sidebar.write(f"Welcome, **{st.session_state['username']}**")
        st.sidebar.write(f"Role: **{st.session_state['role']}**")
        
        if st.sidebar.button("Logout"):
            st.session_state['logged_in'] = False
            st.session_state['role'] = None
            st.session_state['user_id'] = None
            # Clear menu choices
            if "res_menu_choice" in st.session_state:
                del st.session_state["res_menu_choice"]
            st.rerun()
            
        # Route to Dashboard based on Role
        role = st.session_state['role']
        
        if role == "RESEARCHER":
            researcher_dashboard()
        elif role == "HOD":
            hod_dashboard()
        elif role == "REVIEWER":
            reviewer_dashboard()
        elif role == "ADMIN":
            admin_dashboard()
        else:
            st.error("Invalid Role Assignment")

if __name__ == "__main__":
    main()