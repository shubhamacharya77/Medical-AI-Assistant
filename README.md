🏥 Medical AI Assistant
Medical AI Assistant Banner

An advanced, production-grade medical consultation and literature retrieval assistant powered by FastAPI, LangGraph, and LangChain. The system implements a dual-path workflow: a Medical Agent path that dynamically selects external tools (such as PubMed, OpenFDA, and Tavily clinical search) to answer general medical queries, and a RAG (Retrieval-Augmented Generation) path that queries user-uploaded medical documentation stored in a local ChromaDB vector database.

🚀 Key Features
Multi-Route Workflow (LangGraph): Orchestrates agent state and execution paths dynamically based on user preferences (rag_check).
Tool-Equipped Agent:
PubMed Literature Search: Queries MEDLINE/PubMed using BioPython (Entrez) to retrieve abstracts and titles of relevant scientific studies and clinical trials.
OpenFDA Drug Database: Integrates directly with the OpenFDA API to retrieve dosage, indications, warnings, and generic/manufacturer details.
Tavily Clinical Guideline Search: Performs advanced web searches scoped strictly to official medical repositories (e.g., who.int, nice.org.uk, diabetesjournals.org).
Wikipedia Disease Summaries: Fast retrieval of general definitions, symptoms, and disease overviews.
Retrieval-Augmented Generation (RAG):
Upload PDF documents to build a persistent local knowledge base in ChromaDB.
Auto-chunking using LangChain's RecursiveCharacterTextSplitter.
Generates high-quality vector embeddings using local HuggingFace Transformers.
Enterprise Guardrails: Rigid system prompt guidelines ensuring that medical information source citations are included, and diagnoses or professional replacement suggestions are explicitly caveated.
📐 Architecture & Workflow
The orchestration is managed via a stateful LangGraph pipeline, routing requests between RAG-based search and API tool classification:

Workflow Graph

📂 Project Structure
text

Medical AI Assistant/
├── main.py                     # Entry point; initializes FastAPI application
├── pyproject.toml              # Project configuration and uv dependencies
├── requirements.txt            # Dependency list for legacy installations
├── router/
│   ├── chat.py                 # Chat API route (/chat) to invoke the graph
│   └── document_upload.py      # PDF document processing and embedding upload (/document_upload)
├── service/
│   ├── graph.py                # StateGraph workflow setup and compilation
│   ├── models.py               # Model initializations (ChatGroq and HuggingFaceEmbeddings)
│   ├── nodes.py                # Graph execution nodes (classification, query, response)
│   ├── prompt.py               # Structured prompts (classification, RAG, and final synthesis)
│   ├── state.py                # Pydantic schemas representing the graph state
│   ├── tools.py                # Integrations (PubMed/Entrez, FDA, Tavily, Wikipedia)
│   └── vector.py               # ChromaDB interactions (similarity search and document storage)
└── Store/                      # Directory hosting persistent ChromaDB sqlite3 files


🛠️ Installation & Setup
This project uses modern Python packaging. We recommend using uv for fast package management, though standard pip works as well.

Prerequisites
Python 3.12 or higher
Active API credentials for:
Groq (LLM inference)
Tavily (Clinical web search)
Step 1: Clone and Navigate
bash

cd "Medical AI Assistant"
Step 2: Set Up Virtual Environment
Using uv:

bash

uv venv
source .venv/bin/activate
uv sync
Using pip:

bash

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
Step 3: Configure Environment Variables
Create a .env file in the root directory and add the following keys:

env

# Models
groq_chat_model="llama-3.1-70b-versatile"
huggingface_embedding_model="sentence-transformers/all-MiniLM-L6-v2"

# API Keys

GROQ_API_KEY="your-groq-api-key"
TAVILY_API_KEY="your-tavily-api-key"
NOTE

BioPython's PubMed retrieval uses Entrez. You can configure your email in service/tools.py (Entrez.email) to comply with NCBI guidelines and prevent rate-limiting.

🖥️ Running the Application
Start the FastAPI application using uvicorn:

bash

uvicorn main:app --reload --port 8000
The server will be available at http://127.0.0.1:8000. You can access the interactive API docs at http://127.0.0.1:8000/docs.

📡 API Reference
1. Health Check
Endpoint: GET /
Description: Verifies that the FastAPI server is running.
Response:
json

{
  "message": "server is running !"
}
2. Upload Document (RAG Base)
Endpoint: POST /document_upload
Format: multipart/form-data
Payload:
file: (Binary PDF file)
Description: Parses the PDF, splits it into chunks of 500 characters (100 overlap), computes vector embeddings, and stores them in ChromaDB.
Response:
json

{
  "message": "Documents added successfully"
}
3. Query Assistant
Endpoint: POST /chat
Format: application/json
Payload:
json

{
  "user_query": "What are the latest NICE guidelines for managing Type 2 Diabetes?",
  "rag_check": false
}
Description: Routes queries through the LangGraph engine. If rag_check is true, searches ChromaDB. If false, classifies medical intent and calls appropriate web/database tools before synthesizing a clinical-grade response.
Response:
json

{
  "message": {
    "user_query": "What are the latest NICE guidelines for managing Type 2 Diabetes?",
    "rag_check": false,
    "classification_and_tool_response": [
      {
        "tool_name": "clinical_guideline",
        "tool_result": {
          "clinical_guideline": {
            "answer": "According to the NICE guidelines...",
            "guidelines": [
              {
                "title": "Type 2 diabetes in adults: management",
                "url": "https://www.nice.org.uk/guidance/ng28",
                "content": "NG28 guideline recommends..."
              }
            ]
          }
        }
      }
    ],
    "rag_docs": [],
    "medical_response": "Based on the clinical guidelines from NICE...",
    "rag_response": "User did not request RAG information."
  }
}
🔒 Safety and Disclaimers
This assistant uses automated tools to compile medical information. It is designed to act as a research and educational assistant. All outputs should be cross-referenced with official medical guidelines and double-checked by certified clinical practitioners. Do not use this tool as a replacement for professional clinical judgment.