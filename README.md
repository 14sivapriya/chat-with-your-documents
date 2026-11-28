
# 📚 Chat with Your Documents

An AI-powered PDF chatbot that allows users to upload PDF documents and ask questions about their content using Retrieval-Augmented Generation (RAG).

## 🚀 Features

- Upload PDF documents.
- Extract text from PDF files.
- Split text into smaller chunks.
- Generate embeddings using Google Gemini.
- Store and search embeddings using FAISS.
- Retrieve relevant information using similarity search.
- Generate answers using Gemini AI.
- Maintain chat history for multiple questions.
- Reuse previously generated embeddings for the same PDF.
- Handle common document processing and API errors.

## 🛠️ Technologies Used

- Python
- Streamlit
- LangChain
- Google Gemini API
- FAISS
- PyPDF
- Google Generative AI Embeddings

## 🧠 How It Works

This project follows a Retrieval-Augmented Generation (RAG) workflow.

1. User uploads a PDF document.
2. Text is extracted using PyPDF.
3. Extracted text is divided into smaller chunks.
4. Gemini generates embeddings for the chunks.
5. FAISS stores the embeddings.
6. User submits a question.
7. FAISS retrieves the three most relevant chunks.
8. Retrieved content is passed as context to Gemini.
9. Gemini generates an answer based on the retrieved document content.

## 📂 Project Structure

```text
chat-with-your-documents/
│
├── app.py
├── test_gemini.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md
```

## ⚙️ Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Navigate to the project directory

```bash
cd chat-with-your-documents
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the virtual environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Configure your Gemini API key

Create a `.env` file in the project directory:

```env
GOOGLE_API_KEY=your_google_api_key
```

Get your API key from:

https://aistudio.google.com/api-keys

### 7. Run the application

```bash
streamlit run app.py
```

The application will open in your browser.

## 🔐 Environment Variables

The project requires the following environment variable:

- `GOOGLE_API_KEY` – Google Gemini API key.

Never upload your `.env` file or expose your API key publicly.


## 📸 Application Screenshots

### 1. PDF Upload and Document Processing
![PDF Upload](screenshots/s-1.png)

### 2. Text Extraction and Chunking
![Text Chunking](screenshots/s-2.png)

### 3. Embedding Generation and Retrieval
![Embedding Generation](screenshots/s-3.png)

### 4. Chat with Your Document
![Chat Interface](screenshots/s-4.png)

## 👨‍💻 Author

Developed as an AI-powered document question-answering project using Retrieval-Augmented Generation (RAG).
