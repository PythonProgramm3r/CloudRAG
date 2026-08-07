import streamlit as st
import chromadb
import os
import fitz
from google import genai

def get_vector_db(storage_path):
    client = chromadb.PersistentClient(path=storage_path)
    collection = client.get_or_create_collection(name="research_papers")
    return collection

def ingest_directory_to_db(storage_path, collection):
    if collection.count() == 0:
        with st.spinner("Indexing research documents..."):
            docs_added = 0
            for filename in os.listdir(storage_path):
                if not (filename.endswith(".txt") or filename.lower().endswith(".pdf")):
                    continue
                
                file_path = os.path.join(storage_path, filename)
                
                if filename.lower().endswith(".txt"):
                    with open(file_path, "r", encoding="utf-8") as f:
                        content = f.read()
                        if content.strip():
                            collection.add(
                                documents=[content],
                                ids=[filename],
                                metadatas=[{"source": filename, "page": "N/A"}]
                            )
                            docs_added += 1
                
                elif filename.lower().endswith(".pdf"):
                    with fitz.open(file_path) as pdf_doc:
                        for page_num, page in enumerate(pdf_doc):
                            text_content = page.get_text().strip()
                            if text_content:
                                chunk_id = f"{filename}_page_{page_num}"
                                collection.add(
                                    documents=[text_content],
                                    ids=[chunk_id],
                                    metadatas=[{"source": filename, "page": page_num + 1}]
                                )
                                docs_added += 1
            if docs_added > 0:
                st.success(f"Successfully indexed {docs_added} file chunks!")
            else:
                st.warning("No readable .txt or .pdf files found.")

def render_research_qa_tab(storage_path):
    st.subheader("Cloud-Powered Document Search")
    st.markdown("Ask an intricate question based on the uploaded documents.")

    try:
        collection = get_vector_db(storage_path)
        if any(f.lower().endswith('.txt') or f.lower().endswith('.pdf') for f in os.listdir(storage_path)):
            ingest_directory_to_db(storage_path, collection)
    except Exception as e:
        st.error(f"Could not initialize database: {e}")
        st.stop()

    question = st.text_input("Enter your research query:", "What does this data talk about?")

    if st.button("Query Vertex AI", key="research_qa_button"):
        if collection.count() == 0:
            st.error("The database is empty. Please upload a PDF or TXT file first.")
            st.stop()
        
        with st.spinner("Searching files and running inference..."):
            results = collection.query(
                query_texts=[question], 
                n_results=10,
                include=["documents", "metadatas"]
            )
            
            formatted_context_list = []
            if results and results.get('documents') and len(results['documents'][0]) > 0:
                documents = results['documents'][0]
                metadatas = results['metadatas'][0]
                
                for doc, meta in zip(documents, metadatas):
                    safe_meta = meta if meta is not None else {}
                    source_file = safe_meta.get("source", "Unknown File")
                    page_num = safe_meta.get("page", "Unknown Page")
                    
                    chunk_string = f"--- SOURCE: {source_file} | PAGE: {page_num} ---\n{doc}"
                    formatted_context_list.append(chunk_string)
                
                retrieved_context = "\n\n".join(formatted_context_list)
            else:
                retrieved_context = "No relevant context found."
            
            prompt = f"""
            You are an elite research assistant. Answer the question comprehensively based ONLY on the provided context documents.
            If the answer cannot be confidently derived, state that explicitly.
            
            QUESTION: {question}

            CONTEXT:
            {retrieved_context}
            """

            try:
                # Connect to Vertex AI using the enterprise flag for Agent Platform
                client = genai.Client(
                    enterprise=True,
                    project=os.environ.get('GOOGLE_CLOUD_PROJECT'),
                    location=os.environ.get('GOOGLE_CLOUD_LOCATION', 'us-central1')
                )
                
                response = client.models.generate_content(
                    model='gemini-2.5-flash',
                    contents=prompt,
                )
                st.success("Analysis Complete!")
                st.markdown(response.text)
                
                st.divider()
                st.markdown("### Sources Retrieved:")
                unique_sources = set()
                if results and results.get('metadatas') and len(results['metadatas'][0]) > 0:
                    for meta in results['metadatas'][0]:
                        safe_meta = meta if meta is not None else {}
                        source_file = safe_meta.get("source", "Unknown File")
                        page_num = safe_meta.get("page", "Unknown Page")
                        unique_sources.add(f"* **{source_file}** (Page {page_num})")
                    
                    for source in sorted(unique_sources):
                        st.markdown(source)
                else:
                    st.markdown("*No specific sources found in metadata.*")
                    
            except Exception as e:
                st.error(f"Inference failed. Ensure Vertex AI is configured properly. Error: {e}")
