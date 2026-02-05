import streamlit as st
from db import run_query

def admin_dashboard():
    st.title("Admin Dashboard")
    
    menu = ["Manage Users", "Manage Departments", "System Stats", "Profile"]
    choice = st.sidebar.selectbox("Menu", menu)
    
    if choice == "Manage Users":
        st.subheader("Create New User (HoD / Reviewer / Admin)")
        
        depts = run_query("SELECT * FROM departments")
        dept_map = {d['name']: d['id'] for d in depts}
        
        with st.form("create_user"):
            new_user = st.text_input("Username")
            new_pass = st.text_input("Temporary Password", type="password")
            new_name = st.text_input("Full Name")
            new_email = st.text_input("Email")
            new_role = st.selectbox("Role", ["REVIEWER", "HOD", "ADMIN"])
            new_dept = st.selectbox("Department", list(dept_map.keys()))
            
            if st.form_submit_button("Create User"):
                if new_user and new_pass and new_name and new_email:
                    # Local import to avoid circular dependency
                    from auth import hash_password
                    hashed = hash_password(new_pass)
                    try:
                        run_query(
                            """INSERT INTO users (username, password_hash, full_name, email, role, department_id, is_active)
                               VALUES (%s, %s, %s, %s, %s, %s, TRUE)""",
                            (new_user, hashed, new_name, new_email, new_role, dept_map[new_dept]),
                            commit=True
                        )
                        st.success(f"User {new_user} created successfully.")
                    except Exception as e:
                        st.error(f"Error creating user. Username might exist.")
                else:
                    st.error("Fill all fields.")
        
        st.divider()
        st.subheader("Existing Users")
        users = run_query("SELECT id, username, role, is_active FROM users")
        
        # Improved Layout for User List
        h1, h2, h3, h4 = st.columns([2, 2, 2, 4])
        h1.markdown("**Username**")
        h2.markdown("**Role**")
        h3.markdown("**Status**")
        h4.markdown("**Actions**")
        
        if users:
            for u in users:
                col1, col2, col3, col4 = st.columns([2, 2, 2, 4])
                col1.write(u['username'])
                col2.write(u['role'])
                
                status_color = "green" if u['is_active'] else "red"
                status_text = "Active" if u['is_active'] else "Inactive"
                col3.markdown(f":{status_color}[{status_text}]")
                
                if u['role'] != 'ADMIN': 
                    # Action Buttons
                    btn_c1, btn_c2 = col4.columns(2)
                    if btn_c1.button("Toggle", key=f"tog_{u['id']}", help="Toggle Active Status"):
                        new_status = not u['is_active']
                        run_query("UPDATE users SET is_active=%s WHERE id=%s", (new_status, u['id']), commit=True)
                        st.rerun()
                    
                    if btn_c2.button("Delete", key=f"del_{u['id']}", type="primary", help="Permanently Delete User"):
                        run_query("DELETE FROM users WHERE id=%s", (u['id'],), commit=True)
                        st.rerun()
                else:
                    col4.markdown("*System Admin*")
        else:
            st.info("No users found.")

    elif choice == "Manage Departments":
        st.subheader("Add Department")
        new_dept_name = st.text_input("Department Name")
        if st.button("Add"):
            if new_dept_name:
                try:
                    run_query("INSERT INTO departments (name) VALUES (%s)", (new_dept_name,), commit=True)
                    st.success("Department Added")
                except:
                    st.error("Error/Duplicate")
        
        st.write("### Current Departments")
        depts = run_query("SELECT * FROM departments")
        if depts:
            for d in depts:
                st.text(f"- {d['name']}")

    elif choice == "System Stats":
        st.subheader("Statistics")
        user_count = run_query("SELECT role, COUNT(*) as c FROM users GROUP BY role")
        prop_count = run_query("SELECT status, COUNT(*) as c FROM proposals GROUP BY status")
        
        col1, col2 = st.columns(2)
        with col1:
            st.write("Users Breakdown")
            if user_count:
                st.dataframe(user_count)
        with col2:
            st.write("Proposals Status")
            if prop_count:
                st.dataframe(prop_count)

    elif choice == "Profile":
        st.subheader("Update Profile")
        from auth import update_profile
        user = run_query("SELECT * FROM users WHERE id=%s", (st.session_state['user_id'],), fetch_one=True)
        with st.form("admin_profile"):
            fname = st.text_input("Full Name", user['full_name'])
            email = st.text_input("Email", user['email'])
            phone = st.text_input("Phone", user['phone'])
            password = st.text_input("New Password", type="password")
            if st.form_submit_button("Update"):
                update_profile(user['id'], fname, email, phone, password if password else None)
                st.success("Updated")