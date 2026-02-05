import streamlit as st
from db import run_query

def hod_dashboard():
    st.title("HoD Dashboard")
    
    dept_id = st.session_state['dept_id']
    if not dept_id:
        st.error("You are not assigned to a department.")
        return

    menu = ["Monitor Submissions", "Profile"]
    choice = st.sidebar.selectbox("Menu", menu)
    
    if choice == "Monitor Submissions":
        st.subheader("Department Proposals")
        
        # Join with users table to get researcher name
        proposals = run_query("""
            SELECT p.*, u.full_name as researcher_name 
            FROM proposals p 
            JOIN users u ON p.researcher_id = u.id 
            WHERE u.department_id = %s
            ORDER BY p.created_at DESC
        """, (dept_id,))
        
        if proposals:
            for p in proposals:
                with st.expander(f"{p['proposal_code']} - {p['title']} ({p['status']})"):
                    st.write(f"**Researcher:** {p['researcher_name']}")
                    st.write(f"**Budget:** ${p['budget_requested']}")
                    st.write(f"**Description:** {p['description']}")
                    
                    # Logic: Assign Reviewer
                    if p['status'] == 'SUBMITTED':
                        st.divider()
                        st.write("### Assign Reviewer")
                        reviewers = run_query("SELECT id, full_name FROM users WHERE role='REVIEWER' AND department_id=%s", (dept_id,))
                        if reviewers:
                            rev_options = {r['full_name']: r['id'] for r in reviewers}
                            selected_rev = st.selectbox("Select Reviewer", list(rev_options.keys()), key=f"rev_{p['id']}")
                            if st.button("Assign", key=f"assign_{p['id']}"):
                                run_query(
                                    "UPDATE proposals SET assigned_reviewer_id=%s, status='ASSIGNED' WHERE id=%s",
                                    (rev_options[selected_rev], p['id']),
                                    commit=True
                                )
                                st.success("Reviewer Assigned!")
                                st.rerun()
                        else:
                            st.warning("No reviewers found in this department.")
                            
                    # Logic: Final Decision (After Review)
                    elif p['status'] in ['IN_REVIEW', 'ASSIGNED']: # Check if review exists
                        reviews = run_query("""
                            SELECT r.*, u.full_name as reviewer_name 
                            FROM proposal_reviews r 
                            JOIN users u ON r.reviewer_id = u.id 
                            WHERE r.proposal_id=%s
                        """, (p['id'],))
                        
                        if reviews:
                            st.divider()
                            st.success("Review Received")
                            for r in reviews:
                                st.write(f"**Reviewer:** {r['reviewer_name']}")
                                st.write(f"**Recommendation:** {r['recommendation']}")
                                st.write(f"**Comments:** {r['comments']}")
                                
                            st.write("### Final Decision")
                            decision = st.radio("Select Decision", ['ACCEPTED', 'REJECTED', 'REVISION'], key=f"dec_{p['id']}")
                            if st.button("Submit Decision", key=f"btn_dec_{p['id']}"):
                                run_query("UPDATE proposals SET status=%s WHERE id=%s", (decision, p['id']), commit=True)
                                st.success(f"Proposal marked as {decision}")
                                st.rerun()
                        else:
                            st.info("Waiting for reviewer to submit evaluation.")
        else:
            st.info("No proposals found for your department.")

    elif choice == "Profile":
        # Profile Logic
        st.subheader("Update Profile")
        from auth import update_profile
        user = run_query("SELECT * FROM users WHERE id=%s", (st.session_state['user_id'],), fetch_one=True)
        with st.form("hod_profile"):
            fname = st.text_input("Full Name", user['full_name'])
            email = st.text_input("Email", user['email'])
            phone = st.text_input("Phone", user['phone'])
            password = st.text_input("New Password", type="password")
            if st.form_submit_button("Update"):
                update_profile(user['id'], fname, email, phone, password if password else None)
                st.success("Updated")
