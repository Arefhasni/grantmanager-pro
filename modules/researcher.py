import streamlit as st
import uuid
import os
from db import run_query, get_departments
from utils import save_uploaded_file

def researcher_dashboard():
    st.title("Researcher Dashboard")
    
    # Initialize menu choice in session state if not present
    if "res_menu_choice" not in st.session_state:
        st.session_state["res_menu_choice"] = "My Proposals"

    menu = ["My Proposals", "Create Proposal", "Profile"]
    # Bind selectbox to session state key to allow programmatic navigation
    choice = st.sidebar.selectbox("Menu", menu, key="res_menu_choice")
    
    user_id = st.session_state['user_id']
    
    # --- CREATE PROPOSAL PAGE ---
    if choice == "Create Proposal":
        st.header("📝 Submit New Research Proposal")
        st.markdown("---")
        
        with st.form("create_proposal_form"):
            col1, col2 = st.columns(2)
            with col1:
                title = st.text_input("Project Title")
                
                # Fetch departments for categories
                depts = get_departments()
                dept_names = [d['name'] for d in depts] if depts else []
                category = st.selectbox("Research Category", dept_names)
                
            with col2:
                budget = st.number_input("Budget Requested ($)", min_value=0.0, step=100.0, format="%.2f")
                # Placeholder for future expansion
            
            description = st.text_area("Project Description", height=200, help="Detailed explanation of the research goals.")
            uploaded_file = st.file_uploader("Upload Proposal Document (PDF/DOCX)", type=['pdf', 'docx', 'doc'])
            
            submit_btn = st.form_submit_button("Submit Proposal", type="primary")
            
            if submit_btn:
                if title and description and uploaded_file:
                    file_path = save_uploaded_file(uploaded_file)
                    proposal_code = f"RES-{uuid.uuid4().hex[:6].upper()}"
                    
                    success = run_query(
                        """INSERT INTO proposals (proposal_code, title, category, budget_requested, description, file_path, researcher_id, status)
                           VALUES (%s, %s, %s, %s, %s, %s, %s, 'SUBMITTED')""",
                        (proposal_code, title, category, budget, description, file_path, user_id),
                        commit=True
                    )
                    if success:
                        st.success(f"Proposal {proposal_code} submitted successfully!")
                        # Redirect to My Proposals to see the new item
                        st.session_state["res_menu_choice"] = "My Proposals"
                        st.rerun()
                    else:
                        st.error("Failed to submit proposal due to a database error.")
                else:
                    st.warning("Please fill all fields and upload a proposal document.")
    
    # --- MY PROPOSALS PAGE ---
    elif choice == "My Proposals":
        st.subheader("My Proposals")
        proposals = run_query("SELECT * FROM proposals WHERE researcher_id = %s ORDER BY created_at DESC", (user_id,))
        
        if proposals:
            for p in proposals:
                status_color = {
                    "SUBMITTED": "blue",
                    "ACCEPTED": "green",
                    "REJECTED": "red",
                    "REVISION": "orange",
                    "IN_REVIEW": "violet"
                }.get(p['status'], "grey")
                
                with st.expander(f"{p['proposal_code']} - {p['title']}"):
                    st.markdown(f"**Status:** :{status_color}[{p['status']}]")
                    st.write(f"**Category:** {p['category']}")
                    st.write(f"**Budget:** ${p['budget_requested']}")
                    st.write(f"**Description:** {p['description']}")
                    
                    # Show review feedback if available
                    if p['status'] in ['REVISION', 'REJECTED', 'ACCEPTED']:
                        reviews = run_query("SELECT * FROM proposal_reviews WHERE proposal_id = %s", (p['id'],))
                        if reviews:
                            st.info("📋 **Reviewer Feedback:**")
                            for r in reviews:
                                st.write(f"**Recommendation:** {r['recommendation']}")
                                st.write(f"**Comments:** {r['comments']}")
                    
                    # Edit functionality for REVISION status
                    if p['status'] == 'REVISION':
                        st.divider()
                        st.warning("⚠️ This proposal needs revision. You can update it below.")
                        with st.form(key=f"edit_form_{p['id']}"):
                            new_title = st.text_input("Update Title", p['title'])
                            new_desc = st.text_area("Update Description", p['description'])
                            new_file = st.file_uploader("Upload New Version (Optional)")
                            
                            if st.form_submit_button("Resubmit Proposal"):
                                update_query = "UPDATE proposals SET title=%s, description=%s, status='SUBMITTED'"
                                params = [new_title, new_desc]
                                
                                if new_file:
                                    new_path = save_uploaded_file(new_file)
                                    update_query += ", file_path=%s"
                                    params.append(new_path)
                                    
                                update_query += " WHERE id=%s"
                                params.append(p['id'])
                                
                                run_query(update_query, tuple(params), commit=True)
                                st.success("Proposal revised and resubmitted!")
                                st.rerun()
        else:
            st.info("No proposals found.")
            st.markdown("---")
            # Replaced button with instruction to avoid session state key modification error
            st.markdown(
                """
                <div style="text-align: center; padding: 20px; border: 1px solid #333; border-radius: 10px; background-color: #0e1117;">
                    <h3>🚀 Ready to submit your research?</h3>
                    <p style="color: #bbb;">To create a new proposal, please go to the <strong>Sidebar Menu</strong> on the left and select <strong>'Create Proposal'</strong>.</p>
                </div>
                """,
                unsafe_allow_html=True
            )

    # --- PROFILE PAGE ---
    elif choice == "Profile":
        st.subheader("Update Profile")
        user = run_query("SELECT * FROM users WHERE id=%s", (user_id,), fetch_one=True)
        with st.form("profile_form"):
            fname = st.text_input("Full Name", user['full_name'])
            email = st.text_input("Email", user['email'])
            phone = st.text_input("Phone", user['phone'])
            password = st.text_input("New Password (leave blank to keep current)", type="password")
            if st.form_submit_button("Update Profile"):
                from auth import update_profile
                if update_profile(user_id, fname, email, phone, password if password else None):
                    st.success("Profile Updated Successfully")
                else:
                    st.error("Error updating profile")