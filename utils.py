import os
import uuid
import streamlit as st

UPLOAD_DIR = "uploads"

if not os.path.exists(UPLOAD_DIR):
    os.makedirs(UPLOAD_DIR)

def save_uploaded_file(uploaded_file):
    """Saves a streamlit uploaded file to disk with a unique name."""
    if uploaded_file is None:
        return None
    
    file_extension = os.path.splitext(uploaded_file.name)[1]
    unique_filename = f"{uuid.uuid4()}{file_extension}"
    file_path = os.path.join(UPLOAD_DIR, unique_filename)
    
    with open(file_path, "wb") as f:
        f.write(uploaded_file.getbuffer())
    
    return file_path

def get_file_download_link(file_path, link_text="Download File"):
    """Generates a download button for a file path."""
    if file_path and os.path.exists(file_path):
        with open(file_path, "rb") as file:
            btn = st.download_button(
                label=link_text,
                data=file,
                file_name=os.path.basename(file_path),
                mime="application/octet-stream"
            )
        return btn
    else:
        st.warning("File not found on server.")
        return None
