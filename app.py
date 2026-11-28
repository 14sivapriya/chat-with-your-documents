
import os
import io
import hashlib
import streamlit as st

from google import genai
from pypdf import PdfReader
from pypdf.errors import PdfReadError
from dotenv import load_dotenv

from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import FAISS


# =====================================
# 1. PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="Chat with Your Documents",
    page_icon="📚",
    layout="wide"
)


# =====================================
# 2. LOAD ENVIRONMENT VARIABLES
# =====================================

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")

if not api_key:
    st.error("Google API key not found. Check your .env file.")
    st.stop()


# =====================================
# 3. INITIALIZE GEMINI CLIENT
# =====================================

try:
    client = genai.Client(
        api_key=api_key,
        http_options={"api_version": "v1beta"}
    )
except Exception:
    st.error("Unable to initialize Gemini. Check your API configuration.")
    st.stop()


# =====================================
# 4. INITIALIZE EMBEDDINGS
# =====================================

@st.cache_resource
def get_embeddings(api_key):
    return GoogleGenerativeAIEmbeddings(
        model="gemini-embedding-001",
        google_api_key=api_key
    )


try:
    embeddings = get_embeddings(api_key)
except Exception:
    st.error("Unable to initialize the embedding model.")
    st.stop()


# =====================================
# 5. STREAMLIT PAGE CONTENT
# =====================================

st.title("📚 Chat with Your Documents")

st.write(
    "Upload a PDF document and ask questions using AI."
)


# =====================================
# 6. PDF UPLOAD
# =====================================

uploaded_file = st.file_uploader(
    "Choose a PDF document",
    type=["pdf"]
)


if uploaded_file is not None:

    try:

        pdf_bytes = uploaded_file.getvalue()

        # Generate PDF fingerprint
        file_hash = hashlib.sha256(pdf_bytes).hexdigest()

        # =====================================
        # 7. PROCESS NEW PDF
        # =====================================

        if st.session_state.get("file_hash") != file_hash:

            st.info("New PDF detected. Processing document...")

            # STEP 1: READ PDF

            try:
                pdf_reader = PdfReader(io.BytesIO(pdf_bytes))

                if pdf_reader.is_encrypted:
                    st.error("This PDF is password-protected.")
                    st.stop()

                extracted_text = ""

                for page in pdf_reader.pages:
                    text = page.extract_text()

                    if text:
                        extracted_text += text + "\n"

            except Exception:
                st.error(
                    "Unable to read this PDF. Please upload a valid PDF."
                )
                st.stop()

            # STEP 2: TEXT CHUNKING

            text_splitter = RecursiveCharacterTextSplitter(
                chunk_size=1000,
                chunk_overlap=200
            )

            chunks = text_splitter.split_text(extracted_text)

            if not chunks:
                st.error(
                    "No readable text found in this PDF. "
                    "Please upload a text-based PDF."
                )
                st.stop()

            # STEP 3: GENERATE EMBEDDINGS

            try:

                with st.spinner(
                    "Generating embeddings and storing in FAISS..."
                ):

                    vector_store = FAISS.from_texts(
                        texts=chunks,
                        embedding=embeddings
                    )

            except Exception:
                st.error(
                    "Unable to process the document. "
                    "Please check your API connection and try again."
                )
                st.stop()

            # Save processed document

            st.session_state.file_hash = file_hash
            st.session_state.extracted_text = extracted_text
            st.session_state.chunks = chunks
            st.session_state.vector_store = vector_store

            # Reset chat for new PDF

            st.session_state.chat_history = []

            st.success(
                "Embeddings generated and stored in FAISS!"
            )

        else:

            # Reuse existing embeddings

            extracted_text = st.session_state.extracted_text
            chunks = st.session_state.chunks
            vector_store = st.session_state.vector_store

            st.success(
                "Previously generated embeddings reused!"
            )

        # =====================================
        # 8. DISPLAY PDF INFORMATION
        # =====================================

        st.write("PDF uploaded successfully!")

        st.write(f"Extracted characters: {len(extracted_text)}")

        st.write(f"Total text chunks: {len(chunks)}")

        st.write(f"Total vectors stored: {len(chunks)}")

        with st.expander("View extracted text"):

            st.text_area(
                "PDF Content",
                extracted_text,
                height=300
            )

        # =====================================
        # 9. VIEW TEXT CHUNKS
        # =====================================

        st.subheader("✂️ Text Chunking")

        with st.expander("View text chunks"):

            for i, chunk in enumerate(chunks):

                st.write(f"Chunk {i + 1}")
                st.write(chunk)
                st.divider()

        # =====================================
        # 10. CHAT WITH YOUR DOCUMENT
        # =====================================

        st.subheader("💬 Chat with Your Document")

        if "chat_history" not in st.session_state:
            st.session_state.chat_history = []

        question = st.chat_input(
            "Ask a question about your PDF..."
        )

        if question:

            # STEP 1: SIMILARITY SEARCH

            try:

                with st.spinner("Searching relevant information..."):

                    relevant_docs = vector_store.similarity_search(
                        question,
                        k=3
                    )

            except Exception:
                st.error(
                    "Unable to search the document. Please try again."
                )
                relevant_docs = []

            if not relevant_docs:

                st.warning("No relevant information could be retrieved.")

            else:

                # STEP 2: PREPARE CONTEXT

                context = "\n\n".join(
                    [doc.page_content for doc in relevant_docs]
                )

                prompt = f"""
You are a helpful document assistant.

Answer the user's question using only the
information provided in the context.

If the answer is not available in the context,
clearly say that the information was not found
in the uploaded document.

Do not invent information.

Context:
{context}

Question:
{question}

Answer:
"""

                # STEP 3: GENERATE AI ANSWER

                try:

                    with st.spinner(
                        "Gemini is generating your answer..."
                    ):

                        response = client.interactions.create(
                            model="gemini-3.5-flash-lite",
                            input=prompt
                        )

                    answer = response.output_text

                    if not answer:
                        st.error("Gemini returned an empty response.")

                    else:

                        st.session_state.chat_history.append({
                            "question": question,
                            "answer": answer
                        })

                except Exception:
                    st.error(
                        "Unable to generate an answer. "
                        "Please try again."
                    )

        # =====================================
        # 11. DISPLAY CHAT HISTORY
        # =====================================

        for chat in st.session_state.chat_history:

            with st.chat_message("user"):
                st.write(chat["question"])

            with st.chat_message("assistant"):
                st.write(chat["answer"])

    except Exception:
        st.error(
            "Something went wrong while processing your document. "
            "Please try again."
        )
