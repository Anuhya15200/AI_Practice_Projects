import streamlit as st
import tempfile
import os

from ingestion import load_pdf
from chunking import create_chunks

from faiss_store import (
    load_embedding_model,
    create_faiss_index,
    search_similar_chunks
)

from llm import generate_answer


# ==========================================
# CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="Basic RAG Chatbot",
    page_icon="🤖",
    layout="wide"
)


# ==========================================
# LOAD EMBEDDING MODEL
# ==========================================

@st.cache_resource
def get_embedding_model():

    return load_embedding_model()


# ==========================================
# PROCESS PDF DOCUMENT
# ==========================================

def process_pdf(uploaded_file):

    # Save uploaded PDF temporarily
    with tempfile.NamedTemporaryFile(
        delete=False,
        suffix=".pdf"
    ) as temp_file:

        temp_file.write(uploaded_file.getvalue())

        temp_path = temp_file.name

    try:

        # Step 1: Extract PDF text
        text = load_pdf(temp_path)

        if not text.strip():
            raise ValueError("No text found in the uploaded PDF.")

        # Step 2: Create chunks
        chunks = create_chunks(text)

        if not chunks:
            raise ValueError("No chunks were generated.")

        # Step 3: Load embedding model
        model = get_embedding_model()

        # Step 4: Generate embeddings
        embeddings = model.encode(
            chunks,
            convert_to_numpy=True,
            normalize_embeddings=True
        ).astype("float32")

        # Step 5: Create FAISS index
        index = create_faiss_index(embeddings)

        return chunks, index, model

    finally:

        if os.path.exists(temp_path):
            os.remove(temp_path)


# ==========================================
# CHATBOT HEADER
# ==========================================

st.title("🤖 Basic RAG Chatbot")

st.write(
    "Upload your PDF documents and ask questions "
    "based on their contents."
)


# ==========================================
# SIDEBAR - PDF UPLOAD
# ==========================================

st.sidebar.header("📄 Document Upload")

uploaded_file = st.sidebar.file_uploader(
    "Upload your PDF",
    type=["pdf"]
)


if st.sidebar.button("Process PDF"):

    if uploaded_file is None:

        st.sidebar.warning("Please upload a PDF first.")

    else:

        try:

            with st.spinner("Processing PDF..."):

                chunks, index, model = process_pdf(
                    uploaded_file
                )

                st.session_state["chunks"] = chunks

                st.session_state["index"] = index

                st.session_state["model"] = model

                st.session_state["processed"] = True

                st.session_state["messages"] = []

                st.session_state["filename"] = uploaded_file.name

            st.sidebar.success("PDF processed successfully!")

            st.sidebar.write(
                f"File: {uploaded_file.name}"
            )

            st.sidebar.write(
                f"Total chunks: {len(chunks)}"
            )

        except Exception as error:

            st.sidebar.error(f"Processing failed: {error}")


# ==========================================
# DOCUMENT STATUS
# ==========================================

if st.session_state.get("processed"):

    st.success(
        f"Document ready: {st.session_state['filename']}"
    )

else:

    st.info("Upload and process a PDF to start chatting.")


# ==========================================
# INITIALIZE CHAT HISTORY
# ==========================================

if "messages" not in st.session_state:

    st.session_state["messages"] = []


# ==========================================
# DISPLAY PREVIOUS MESSAGES
# ==========================================

for message in st.session_state["messages"]:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])


# ==========================================
# USER QUESTION
# ==========================================

question = st.chat_input(
    "Ask a question about your document..."
)


if question:

    # Display user question
    st.session_state["messages"].append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):

        st.markdown(question)

    if not st.session_state.get("processed"):

        answer = "Please upload and process a PDF first."

    else:

        try:

            with st.spinner("Searching documents and generating answer..."):

                # Step 1: Retrieve relevant chunks
                results = search_similar_chunks(
                    question,
                    st.session_state["model"],
                    st.session_state["index"],
                    st.session_state["chunks"]
                )

                # Step 2: Prepare context
                context = "\n\n".join(
                    result["chunk"]
                    for result in results
                )

                # Step 3: Generate answer
                answer = generate_answer(
                    question,
                    context
                )

                # Step 4: Add source information
                if results:

                    answer += "\n\n### Retrieved Sources\n"

                    for i, result in enumerate(results):

                        answer += (
                            f"\n**Source {i + 1}** "
                            f"(Similarity: {result['score']:.4f})\n\n"
                            f"{result['chunk']}\n"
                        )

        except Exception as error:

            answer = f"Error generating response: {error}"

    # Display assistant response
    with st.chat_message("assistant"):

        st.markdown(answer)

    st.session_state["messages"].append({
        "role": "assistant",
        "content": answer
    })


# ==========================================
# CLEAR CHAT
# ==========================================

if st.sidebar.button("Clear Chat"):

    st.session_state["messages"] = []

    st.rerun()