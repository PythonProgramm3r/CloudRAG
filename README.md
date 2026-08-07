# Treasury IT Specialist (AI) Assessment - Secure Document Agent

## Overview
This repository contains a Retrieval-Augmented Generation (RAG) web application designed to securely search and query private domain knowledge. The application allows users to upload PDF and TXT documents, indexes them into a vector database, and leverages a generative AI model to answer complex questions based strictly on the uploaded context.

## Deliverables
*   **Source Code**: Included in this repository.
*   **Deployed Application**: [Insert your Cloud Run URL here]

## Technical Approach & Tools Used
*   **User Interface**: Streamlit is used to provide an intuitive, web-based interface for file uploading and querying.
*   **Vector Database**: ChromaDB handles the localized storage and semantic retrieval of document embeddings.
*   **Document Parsing**: PyMuPDF (`fitz`) is utilized for robust text extraction from uploaded academic PDFs.
*   **Inference Engine**: Google Cloud Vertex AI (Gemini 2.5 Flash) is integrated via the `google-genai` SDK for high-performance, enterprise-grade generation. This architecture deliberately pivots from local inference (e.g., Ollama) to a cloud API to ensure stateless, containerized deployment capabilities.
*   **Deployment**: The application is containerized using Docker and deployed statelessly on Google Cloud Run to provide a secure, scalable, and readily testable web endpoint.

## Assumptions Made
*   **Stateless Environment**: Because cloud containers are stateless, the architecture assumes temporary file processing. Uploaded files are handled via Python's `tempfile` module and indexed in-memory for the duration of the active session.
*   **File Constraints**: The application assumes reasonably sized document uploads appropriate for real-time processing and standard HTTP request limits.
*   **Access**: The deployed Google Cloud Run environment inherently possesses the appropriate service account permissions to securely invoke the Vertex AI API without requiring explicit credential files in the repository.

## Setup and Run Instructions

### Local Execution
1. Clone this repository to your local machine.
2. Ensure you have Python 3.11+ installed.
3. Install the required dependencies:
   `pip install -r requirements.txt`
4. Authenticate with Google Cloud to enable Vertex AI access:
   `gcloud auth application-default login`
5. Set your Google Cloud environment variables:
   `export GOOGLE_CLOUD_PROJECT="your-project-id"`
   `export GOOGLE_CLOUD_LOCATION="us-central1"`
6. Run the Streamlit application:
   `streamlit run app.py`
s GOOGLE_CLOUD_PROJECT=your-project-id,GOOGLE_CLOUD_LOCATION=us-central1`

### Cloud Deployment
The repository includes a `Dockerfile` for deployment to Google Cloud Run. From the project root, execute the following command to build and deploy the container automatically. 

*Note: The `--memory=2Gi` flag is required to ensure the container has sufficient RAM to process document embeddings via PyMuPDF and ChromaDB without encountering an Out of Memory (OOM) termination.*

`gcloud run deploy treasury-assessment-app --source . --port 8080 --region us-central1 --allow-unauthenticated --memory=2Gi --set-env-vars GOOGLE_CLOUD_PROJECT=your-project-id,GOOGLE_CLOUD_LOCATION=us-central1`
