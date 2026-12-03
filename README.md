# DocuMind – Domain-Specific RAG Chatbot

DocuMind is an AI-powered PDF question-answering application that allows users to upload PDF documents and ask questions based on their content.

It uses Retrieval-Augmented Generation (RAG) to retrieve relevant information from uploaded documents and generate accurate, context-based answers using a Large Language Model (LLM).

## Features

- **PDF Upload:** Upload one or multiple PDF documents.
- **Text Extraction:** Extract text from uploaded PDF files.
- **Text Chunking:** Divide extracted text into smaller chunks for efficient retrieval.
- **Semantic Search:** Find relevant information using Sentence Transformers and FAISS.
- **AI-Powered Answers:** Generate answers using the Groq API.
- **Source References:** Display the source document and page number used to generate answers.
- **Context-Based Responses:** Answer questions using uploaded documents rather than general knowledge.
- **Chat History:** Maintain conversation history during the application session.
- **New Chat:** Start a new conversation without re-uploading processed documents.
- **User-Friendly Interface:** Interactive interface built using Streamlit.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Web application interface |
| PyPDF | PDF text extraction |
| Sentence Transformers | Text embeddings |
| FAISS | Vector similarity search |
| Groq API | Large Language Model integration |
| NumPy | Numerical operations |
| python-dotenv | Environment variable management |

## Project Structure

```text
domain_rag_chatbot/
│
├── assets/
│   └── documind_logo.png
│
├── documents/
│
├── app.py
├── document_loader.py
├── text_chunker.py
├── vector_store.py
├── llm.py
├── prompt.py
│
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

### File Description

| File | Description |
|---|---|
| `app.py` | Main Streamlit application |
| `document_loader.py` | Extracts text from PDF documents |
| `text_chunker.py` | Splits extracted text into smaller chunks |
| `vector_store.py` | Generates embeddings and performs similarity search |
| `llm.py` | Connects to the Groq API and generates answers |
| `prompt.py` | Defines the system instructions and prompt template |
| `requirements.txt` | Contains project dependencies |
| `.env` | Stores the Groq API key |
| `assets/` | Contains application logo and other assets |

## Installation and Setup

### 1. Clone or Download the Project

Download the project and open its folder in VS Code.

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

### 3. Activate the Virtual Environment

For Windows PowerShell:

```powershell
.\venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the project root directory.

Add your Groq API key:

```env
GROQ_API_KEY=your_groq_api_key
```

Replace `your_groq_api_key` with your actual API key.

### 6. Run the Application

```bash
streamlit run app.py
```

The application will open in your default web browser.

## How DocuMind Works

DocuMind follows a Retrieval-Augmented Generation (RAG) architecture.

1. **Document Upload:** The user uploads one or more PDF documents.
2. **Text Extraction:** Text is extracted from the uploaded PDF files.
3. **Text Chunking:** Extracted text is divided into smaller chunks.
4. **Embedding Generation:** Sentence Transformers converts text chunks into numerical vector representations.
5. **Vector Storage:** FAISS stores the embeddings for efficient similarity search.
6. **Question Processing:** The user's question is converted into an embedding.
7. **Information Retrieval:** FAISS retrieves the most relevant text chunks.
8. **Answer Generation:** Retrieved context and the user's question are sent to the Groq API.
9. **Response Display:** The generated answer and relevant source references are displayed in the Streamlit interface.

## RAG Architecture

```text
        User
         |
         v
   Upload PDF Files
         |
         v
    Text Extraction
         |
         v
     Text Chunking
         |
         v
  Embedding Generation
         |
         v
    FAISS Vector Store
         |
         |
    User Asks Question
         |
         v
  Question Embedding
         |
         v
   Similarity Search
         |
         v
  Retrieve Relevant Chunks
         |
         v
      Groq LLM
         |
         v
    Generate Answer
         |
         v
  Answer + Source References
```

## Limitations

- The application currently supports PDF documents.
- Scanned PDFs without extractable text are not supported.
- Answers depend on the information available in uploaded documents.
- The Groq API requires an internet connection.
- Chat history and processed document indexes are maintained during the current application session and are not permanently stored.

## Future Improvements

- Persistent storage of uploaded documents.
- Save and retrieve previous conversations.
- Support for additional document formats such as DOCX and TXT.
- Improved document retrieval and ranking.
- User authentication and document management.
- Export chat responses.

## License

This project is developed for educational and learning purposes.
