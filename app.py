import os
import tempfile
import streamlit as st
from app_tab1 import render_research_qa_tab

st.header("Secure Research Assistant (Cloud Edition)", divider="blue")

st.sidebar.header("Document Upload")
st.sidebar.markdown("Upload your research documents (PDF or TXT) below. These will be processed temporarily for this session.")

# Dynamic file uploads replace the static local directory
uploaded_files = st.sidebar.file_uploader("Upload Documents", type=["pdf", "txt"], accept_multiple_files=True)

# Create a temporary directory for this specific session
temp_dir = tempfile.mkdtemp()

if uploaded_files:
    for uploaded_file in uploaded_files:
        file_path = os.path.join(temp_dir, uploaded_file.name)
        with open(file_path, "wb") as f:
            f.write(uploaded_file.getbuffer())
    
    st.sidebar.success(f"Successfully uploaded {len(uploaded_files)} files!")

# Pass the temporary directory to the processing tab
render_research_qa_tab(temp_dir)
