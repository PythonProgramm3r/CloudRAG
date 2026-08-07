import os
import tempfile
import streamlit as st
from app_tab1 import render_research_qa_tab

st.header("Secure Research Assistant (Cloud Edition)", divider="blue")

st.sidebar.header("Document Upload")
st.sidebar.markdown("Upload your research documents (PDF or TXT) below. These will be processed temporarily for this session.")

# --- THE FIX: Lock the temporary directory into the session state ---
if "temp_dir" not in st.session_state:
    st.session_state.temp_dir = tempfile.mkdtemp()
    
temp_dir = st.session_state.temp_dir
# ------------------------------------------------------------------

uploaded_files = st.sidebar.file_uploader("Upload Documents", type=["pdf", "txt"], accept_multiple_files=True)

if uploaded_files:
    for uploaded_file in uploaded_files:
        file_path = os.path.join(temp_dir, uploaded_file.name)
        # Only write the file if it hasn't been written yet to save processing time
        if not os.path.exists(file_path):
            with open(file_path, "wb") as f:
                f.write(uploaded_file.getbuffer())
    
    st.sidebar.success(f"Successfully uploaded {len(uploaded_files)} files!")

# Pass the persistent directory to the processing tab
render_research_qa_tab(temp_dir)
