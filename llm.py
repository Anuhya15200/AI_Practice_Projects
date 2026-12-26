import ollama

from ingestion import load_pdf
from chunking import create_chunks

from faiss_store import (
    load_embedding_model,
    load_faiss_index,
    search_similar_chunks
)


# ==========================================
# CONFIGURATION
# ==========================================

PDF_PATH = "documents/employee-policy.pdf"

LLM_MODEL = "qwen2.5:3b"

TOP_K = 3


# ==========================================
# RETRIEVE RELEVANT DOCUMENT CHUNKS
# ==========================================

def retrieve_context(question, model, index, chunks):

    print("\nSearching relevant document chunks...")

    results = search_similar_chunks(
        question,
        model,
        index,
        chunks
    )

    context = ""

    for i, result in enumerate(results):

        context += f"""

        Context {i + 1}:

        {result['chunk']}

        Similarity Score: {result['score']}

        """

    return context, results


# ==========================================
# GENERATE ANSWER USING LLM
# ==========================================

def generate_answer(question, context):

    prompt = f"""

    You are an intelligent employee policy chatbot.

    Answer the user's question using ONLY the
    information available in the provided context.

    Instructions:

    1. Do not use external knowledge.
    2. Do not invent information.
    3. If the answer is unavailable in the context,
       clearly say that the information is not available
       in the employee policy document.
    4. Give clear and concise answers.

    CONTEXT:

    {context}

    USER QUESTION:

    {question}

    ANSWER:

    """

    response = ollama.chat(

        model=LLM_MODEL,

        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]

    )

    return response["message"]["content"]


# ==========================================
# MAIN EXECUTION
# ==========================================

def main():

    print("\n========== RAG CHATBOT ==========\n")

    # Step 1: Load PDF

    text = load_pdf(PDF_PATH)

    # Step 2: Create chunks

    chunks = create_chunks(text)

    print(f"\nTotal chunks: {len(chunks)}")

    # Step 3: Load embedding model

    model = load_embedding_model()

    # Step 4: Load existing FAISS index

    index = load_faiss_index()

    print("\nFAISS index loaded successfully!")

    # Step 5: Start chatbot

    print("\nChatbot is ready!")

    print("Type 'exit' to stop the chatbot.")

    while True:

        question = input("\nYou: ")

        if question.lower() == "exit":

            print("\nChatbot stopped.")

            break

        if not question.strip():

            print("Please enter a question.")

            continue

        # Step 6: Retrieve relevant context

        context, results = retrieve_context(
            question,
            model,
            index,
            chunks
        )

        # Step 7: Generate answer

        answer = generate_answer(
            question,
            context
        )

        # Step 8: Display answer

        print("\n========== ANSWER ==========\n")

        print(answer)

        print("\n========== SOURCES ==========\n")

        for result in results:

            print(
                f"Similarity Score: {result['score']:.4f}"
            )

            print(result["chunk"])

            print("--------------------------------")


if __name__ == "__main__":

    main()