import streamlit as st
from db import run_query
from utils import get_file_download_link

def reviewer_dashboard():
    st.title("Reviewer Dashboard")
    user_id = st.session_state['user_id']
    
    menu = ["Assigned Proposals", "Profile"]
    choice = st.sidebar.selectbox("Menu", menu)
    
    if choice == "Assigned Proposals":
        st.subheader("My Assignments")
        
        proposals = run_query("""
            SELECT p.*, u.full_name as researcher_name 
            FROM proposals p
            JOIN users u ON p.researcher_id = u.id
            WHERE p.assigned_reviewer_id = %s
            AND p.status IN ('ASSIGNED', 'IN_REVIEW')
        """, (user_id,))
        
        if proposals:
            for p in proposals:
                with st.expander(f"{p['proposal_code']} - {p['title']}"):
                    st.write(f"**Researcher:** {p['researcher_name']}")
                    st.write(f"**Budget:** ${p['budget_requested']}")
                    st.text_area("Description", p['description'], disabled=True)
                    
                    if p['file_path']:
                        get_file_download_link(p['file_path'], "Download Proposal Document")
                    
                    st.divider()
                    st.subheader("Analysis & Recommendation")
                    
                    # Check if already reviewed (though query filters status, safety check)
                    existing_review = run_query("SELECT * FROM proposal_reviews WHERE proposal_id=%s AND reviewer_id=%s", (p['id'], user_id), fetch_one=True)
                    
                    if existing_review:
                        st.success("You have submitted your review.")
                        st.write(f"Recommendation: {existing_review['recommendation']}")
                    else:
                        with st.form(key=f"review_form_{p['id']}"):
                            rec_budget = st.number_input("Recommended Budget ($)", value=float(p['budget_requested']))
                            comments = st.text_area("Evaluation Notes")
                            recommendation = st.selectbox("Recommendation", ["ACCEPT", "REJECT", "REVISION"])
                            
                            if st.form_submit_button("Submit Evaluation"):
                                # 1. Insert Review
                                run_query(
                                    """INSERT INTO proposal_reviews (proposal_id, reviewer_id, comments, recommended_budget, recommendation)
                                       VALUES (%s, %s, %s, %s, %s)""",
                                    (p['id'], user_id, comments, rec_budget, recommendation),
                                    commit=True
                                )
                                # 2. Update Proposal Status
                                run_query("UPDATE proposals SET status='IN_REVIEW' WHERE id=%s", (p['id'],), commit=True)
                                st.success("Evaluation submitted to HoD.")
                                st.rerun()
        else:
            st.info("No pending assignments.")

    elif choice == "Profile":
        st.subheader("Update Profile")
        from auth import update_profile
        user = run_query("SELECT * FROM users WHERE id=%s", (user_id,), fetch_one=True)
        with st.form("rev_profile"):
            fname = st.text_input("Full Name", user['full_name'])
            email = st.text_input("Email", user['email'])
            phone = st.text_input("Phone", user['phone'])
            password = st.text_input("New Password", type="password")
            if st.form_submit_button("Update"):
                update_profile(user['id'], fname, email, phone, password if password else None)
                st.success("Updated")
