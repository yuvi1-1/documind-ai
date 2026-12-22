# 🧠 DocuMind AI

### AI-Powered Technical Documentation Assistant

DocuMind AI is a **Retrieval-Augmented Generation (RAG)** application that allows users to upload technical documentation, search its contents using semantic similarity, and ask natural-language questions about the uploaded material.

Instead of relying solely on an LLM's pretrained knowledge, DocuMind AI retrieves relevant information from the user's documentation and provides it as context to a locally running **Llama 3.2** model.

The system combines:

**Document Processing → Semantic Embeddings → FAISS Retrieval → BGE Reranking → LLM Generation → Source-Grounded Answer**

---

## 🚀 Why DocuMind AI?

Technical documentation can be large, difficult to navigate, and time-consuming to search manually.

Traditional keyword search can fail when the user's question uses terminology different from the documentation.

For example:

> **"What is the smallest deployable unit in Kubernetes?"**

A keyword-based system may struggle if the documentation uses different wording.

DocuMind AI instead understands the **semantic meaning** of the query, retrieves relevant passages, reranks them according to relevance, and provides the retrieved information to an LLM for answer generation.

---

# ✨ Features

- 📄 Upload technical PDF documentation
- 🧩 Automatically extract and chunk document content
- 🔎 Semantic document retrieval using BGE embeddings
- ⚡ Fast vector similarity search using FAISS
- 🎯 BGE cross-encoder reranking for improved relevance
- 🤖 Local LLM inference using Llama 3.2 through Ollama
- 💬 Natural-language question answering
- 🧠 Conversational context through chat history
- 📚 Displays retrieved source chunks alongside answers
- 📊 Shows relevance scores for retrieved sources
- 🔄 Upload and re-index new documentation
- 🖥️ Modern React-based web interface
- 🔌 FastAPI REST backend

---

# 🏗️ System Architecture

```text
                         ┌─────────────────────────┐
                         │       User              │
                         │                         │
                         │ Upload PDF / Ask Query  │
                         └────────────┬────────────┘
                                      │
                                      ▼
                         ┌─────────────────────────┐
                         │     React Frontend      │
                         │       Vite + CSS        │
                         └────────────┬────────────┘
                                      │
                              HTTP REST API
                                      │
                                      ▼
                         ┌─────────────────────────┐
                         │      FastAPI Backend    │
                         │                         │
                         │  /upload     /ask      │
                         └────────────┬────────────┘
                                      │
                   ┌──────────────────┴──────────────────┐
                   │                                     │
                   ▼                                     ▼
        ┌─────────────────────┐              ┌─────────────────────┐
        │  Document Pipeline  │              │    Query Pipeline   │
        └──────────┬──────────┘              └──────────┬──────────┘
                   │                                    │
                   ▼                                    ▼
             PDF Extraction                       Query Embedding
                   │                                    │
                   ▼                                    ▼
              Text Chunking                       FAISS Search
                   │                                    │
                   ▼                                    ▼
          BGE Embeddings                         Candidate Chunks
                   │                                    │
                   ▼                                    ▼
               FAISS Index                         BGE Reranker
                                                        │
                                                        ▼
                                                Top Relevant Chunks
                                                        │
                                                        ▼
                                                Context Construction
                                                        │
                                                        ▼
                                               Llama 3.2 via Ollama
                                                        │
                                                        ▼
                                                Grounded Answer
                                                        │
                                                        ▼
                                             Answer + Source Chunks
```

---

# 🔄 RAG Pipeline

DocuMind AI follows a multi-stage Retrieval-Augmented Generation pipeline.

## 1. Document Upload

The user uploads a PDF through the React frontend.

The frontend sends the document to:

```text
POST /upload
```

The FastAPI backend stores the document and starts the indexing pipeline.

---

## 2. Text Extraction

PDF content is extracted using `pypdf`.

```text
PDF
 ↓
PdfReader
 ↓
Extracted Text
```

The extracted content is then passed to the text splitting stage.

---

## 3. Document Chunking

Large documents cannot efficiently be passed directly to an LLM.

The extracted text is therefore divided into smaller overlapping chunks using:

**RecursiveCharacterTextSplitter**

Configuration:

```text
chunk_size = 1000
chunk_overlap = 200
```

The overlap helps preserve contextual information across chunk boundaries.

For example:

```text
Chunk 1
[------------------------]

          [------------------------]
          Chunk 2
```

This reduces the chance that important information is split between two unrelated chunks.

---

## 4. Generate Embeddings

Each document chunk is converted into a numerical vector using:

```text
BAAI/bge-small-en-v1.5
```

The embedding represents the semantic meaning of the text.

Conceptually:

```text
"Pods are the smallest deployable units..."
                    ↓
              BGE Encoder
                    ↓
          [0.021, -0.184, ...]
```

The embeddings are normalized before being inserted into the vector index.

---

## 5. FAISS Vector Search

DocuMind AI uses:

```text
FAISS IndexFlatIP
```

for vector similarity search.

When a user asks a question, the query is converted into an embedding using the same BGE model.

The system then searches the FAISS index for semantically similar chunks.

```text
User Query
    ↓
Query Embedding
    ↓
FAISS Similarity Search
    ↓
Top Candidate Chunks
```

The system initially retrieves multiple candidates rather than immediately selecting a single result.

This provides a broader candidate set for the reranking stage.

---

# 🎯 6. BGE Reranking

Initial vector retrieval is optimized for speed, but the highest similarity score does not always mean the passage is the best possible answer.

DocuMind AI therefore performs a second-stage reranking step using:

```text
BAAI/bge-reranker-base
```

The process is:

```text
User Query
     │
     ▼
FAISS
     │
     ▼
10 Candidate Chunks
     │
     ▼
BGE Reranker
     │
     ▼
Relevance Scores
     │
     ▼
Top Ranked Chunks
```

The reranker evaluates the relationship between the **query and each candidate passage** more directly.

This creates a two-stage retrieval architecture:

```text
Stage 1: Dense Retrieval
BGE Embeddings + FAISS
        ↓
Fast candidate retrieval

Stage 2: Reranking
BGE Cross Encoder
        ↓
Higher-quality relevance ordering
```

---

# 🤖 7. LLM Generation

The highest-ranked document chunks are combined into a context window and passed to:

```text
Llama 3.2 3B
```

running locally through:

```text
Ollama
```

The application instructs the model to use the retrieved documentation as the primary source of truth.

Conceptually:

```text
User Question
      +
Retrieved Documentation
      +
Conversation History
      ↓
   Prompt
      ↓
 Llama 3.2
      ↓
Grounded Answer
```

Because the model runs locally through Ollama, the application does not require an external LLM API for inference.

---

# 📚 Source-Grounded Responses

DocuMind AI does not return only the generated answer.

The backend also returns the retrieved source chunks and their reranking scores.

Example response structure:

```json
{
  "question": "What is the smallest deployable unit in Kubernetes?",
  "answer": "A Pod is the smallest deployable unit in Kubernetes.",
  "sources": [
    {
      "source": 1,
      "text": "Pods are the smallest deployable units...",
      "score": 8.42
    }
  ]
}
```

The frontend displays these retrieved passages under the generated answer.

This improves:

- Transparency
- Debuggability
- User trust
- Retrieval evaluation

---

# 💬 Conversational Question Answering

DocuMind AI maintains chat history on the frontend.

Previous messages are sent to the backend as:

```json
{
  "question": "...",
  "chat_history": [
    {
      "role": "user",
      "content": "..."
    },
    {
      "role": "assistant",
      "content": "..."
    }
  ]
}
```

The history is incorporated into the generation prompt so that follow-up questions can be handled in conversational context.

Example:

```text
User:
What is a Pod?

AI:
A Pod is the smallest deployable unit...

User:
What does it contain?

AI:
A Pod can contain one or more containers...
```

---

# 🧰 Technology Stack

## AI / Machine Learning

| Technology            | Purpose                   |
| --------------------- | ------------------------- |
| Llama 3.2 3B          | Local language model      |
| Ollama                | Local LLM inference       |
| BGE-small-en-v1.5     | Document/query embeddings |
| BGE-reranker-base     | Retrieval reranking       |
| Sentence Transformers | Embedding generation      |
| FAISS                 | Vector similarity search  |

## Backend

| Technology               | Purpose               |
| ------------------------ | --------------------- |
| Python                   | Core backend language |
| FastAPI                  | REST API              |
| Uvicorn                  | ASGI server           |
| pypdf                    | PDF processing        |
| LangChain Text Splitters | Document chunking     |

## Frontend

| Technology   | Purpose           |
| ------------ | ----------------- |
| React        | User interface    |
| Vite         | Frontend tooling  |
| JavaScript   | Application logic |
| CSS          | UI styling        |
| Lucide React | UI icons          |

---

# 📁 Project Structure

```text
documind-ai/
│
├── backend/
│   │
│   ├── app/
│   │   ├── main.py
│   │   ├── rag.py
│   │   ├── rag_pipeline.py
│   │   ├── search.py
│   │   └── vector_store.py
│   │
│   ├── documents/
│   │
│   ├── requirements.txt
│   └── .gitignore
│
├── frontend/
│   │
│   ├── public/
│   ├── src/
│   │   ├── App.jsx
│   │   ├── App.css
│   │   ├── index.css
│   │   └── main.jsx
│   │
│   ├── package.json
│   └── vite.config.js
│
├── .gitignore
└── README.md
```

---

# 🔌 API Endpoints

## Health Check

```http
GET /health
```

Example:

```json
{
  "status": "healthy",
  "service": "DocuMind AI"
}
```

---

## Upload Document

```http
POST /upload
```

Accepts a PDF file.

The endpoint:

1. Saves the document
2. Extracts its text
3. Splits it into chunks
4. Generates embeddings
5. Builds a FAISS index
6. Persists the vector index
7. Updates the active retrieval pipeline

Example response:

```json
{
  "message": "Document uploaded and indexed successfully",
  "filename": "Concepts.pdf",
  "chunks": 1840
}
```

---

## Ask a Question

```http
POST /ask
```

Request:

```json
{
  "question": "What is a Pod?",
  "chat_history": []
}
```

Response:

```json
{
  "question": "What is a Pod?",
  "answer": "...",
  "sources": []
}
```

---

# ⚙️ Local Setup

## Prerequisites

Install:

- Python 3.10+
- Node.js
- npm
- Ollama

Pull the Llama model:

```bash
ollama pull llama3.2:3b
```

Make sure Ollama is running before asking questions.

---

# 🐍 Backend Setup

Navigate to the backend:

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it on macOS/Linux:

```bash
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Start the FastAPI server:

```bash
uvicorn app.main:app --reload
```

The first start downloads about 1.3 GB of models. Upload a PDF before asking your first question.

The backend will run at:

```text
http://127.0.0.1:8000
```

---

# ⚛️ Frontend Setup

Open another terminal:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

Open the URL displayed by Vite, typically:

```text
http://localhost:5173
```

---

# 🧪 Example Workflow

### Step 1

Upload a technical PDF.

```text
Concepts.pdf
```

### Step 2

The system processes the document:

```text
PDF
 ↓
Text Extraction
 ↓
1840 Chunks
 ↓
BGE Embeddings
 ↓
FAISS Index
```

### Step 3

Ask:

> What is the smallest deployable unit in Kubernetes?

### Step 4

The retrieval pipeline performs:

```text
Question
   ↓
BGE Embedding
   ↓
FAISS Retrieval
   ↓
Candidate Chunks
   ↓
BGE Reranking
   ↓
Top Relevant Chunks
```

### Step 5

The selected context is sent to Llama 3.2.

### Step 6

The application displays:

```text
Generated Answer
       +
Retrieved Sources
       +
Relevance Scores
```

---

# 📊 Example

### Question

> What is the smallest deployable unit in Kubernetes?

### Retrieved Documentation

```text
Pods are the smallest deployable units of computing
that you can create and manage in Kubernetes.
```

### Generated Answer

> A Pod is the smallest deployable unit in Kubernetes.

The source passage is displayed in the UI so the user can verify where the answer came from.

---

# 🔐 Privacy-Oriented Architecture

DocuMind AI is designed around local inference.

The LLM runs locally through Ollama:

```text
Application
     │
     ▼
Local FastAPI Backend
     │
     ▼
Local Retrieval Pipeline
     │
     ▼
Local Llama 3.2
```

This avoids requiring a third-party hosted LLM API for the generation step.

---

# ⚡ Design Decisions

## Why RAG instead of directly prompting an LLM?

A standalone LLM may not have access to private or newly uploaded documentation.

RAG allows the model to answer using information retrieved from the user's documents.

---

## Why FAISS?

FAISS provides efficient vector similarity search and is lightweight enough for local development.

It also allows the retrieval layer to remain independent from the LLM.

---

## Why use a reranker?

Embedding-based retrieval is efficient for finding candidate passages, but a reranker can perform a more detailed query-passage relevance evaluation.

Therefore the system uses:

```text
Fast Retrieval → Accurate Reranking
```

rather than relying on vector similarity alone.

---

## Why Llama 3.2 locally?

Running Llama 3.2 through Ollama provides a simple local inference setup and removes the need for an external API during development.

It also makes the project easier to demonstrate offline.

---

# 🧠 Engineering Highlights

This project demonstrates practical implementation of:

- Retrieval-Augmented Generation
- Dense vector retrieval
- Semantic search
- Embedding models
- Vector databases/indexes
- Cross-encoder reranking
- Local LLM inference
- Prompt engineering
- Conversational context handling
- Document preprocessing
- REST API design
- React frontend development
- End-to-end AI application architecture

---

# 🚧 Current Limitations

The current version is intentionally lightweight and optimized for local development.

Current limitations include:

- PDF-only document ingestion
- In-memory active document state
- FAISS `IndexFlatIP` performs exact similarity search
- No authentication or user accounts
- No persistent conversation database
- Single active document/index at a time
- Local LLM inference depends on available system resources

---

# 🔮 Future Improvements

Potential production improvements include:

### Multi-document knowledge bases

Allow users to maintain multiple collections of documents.

```text
Collection
 ├── Kubernetes
 ├── Docker
 ├── AWS
 └── React
```

### Metadata-aware retrieval

Store:

- Filename
- Page number
- Section
- Document ID

This would allow more precise source citations.

### Streaming responses

Stream LLM tokens to the frontend instead of waiting for the complete response.

### Persistent storage

Introduce a production vector database such as:

- Qdrant
- Milvus
- Pinecone

and a database for users, documents, and conversations.

### Authentication

Add user accounts and document-level access control.

### Deployment

Containerize the complete system and deploy it using:

```text
Docker
   ↓
Kubernetes
   ↓
AWS
```

---

# 📈 Future Production Architecture

```text
                    Users
                      │
                      ▼
               React Frontend
                      │
                      ▼
                API Gateway
                      │
                      ▼
               FastAPI Services
                      │
          ┌───────────┴───────────┐
          │                       │
          ▼                       ▼
    Document Service        Query Service
          │                       │
          ▼                       ▼
    Object Storage          Vector Database
                                  │
                                  ▼
                              Reranker
                                  │
                                  ▼
                              LLM Service
                                  │
                                  ▼
                         Grounded Response
```

---

# 🎯 Project Goal

DocuMind AI was built to explore how modern AI systems can combine **traditional software engineering with retrieval-based machine learning and large language models**.

The project focuses on an important principle of production AI systems:

> **Retrieve relevant information first, then generate the answer using that context.**

Rather than treating the LLM as the entire application, DocuMind AI separates:

```text
Retrieval
   +
Ranking
   +
Generation
   +
User Interface
```

into distinct components that can be independently improved and evaluated.

---

# 👨‍💻 Built With

**Python · FastAPI · React · FAISS · Sentence Transformers · BGE · Llama 3.2 · Ollama · LangChain Text Splitters**

---

## ⭐ If you find this project interesting

DocuMind AI is an ongoing exploration of **RAG systems, semantic retrieval, reranking, and local LLM applications**.
