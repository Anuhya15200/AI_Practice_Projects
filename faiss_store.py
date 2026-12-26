import faiss
import numpy as np

from sentence_transformers import SentenceTransformer

from ingestion import load_pdf
from chunking import create_chunks


# ==========================================
# CONFIGURATION
# ==========================================

PDF_PATH = "documents/employee-policy.pdf"

MODEL_NAME = "all-MiniLM-L6-v2"

TOP_K = 3


# ==========================================
# LOAD EMBEDDING MODEL
# ==========================================

def load_embedding_model():

    print("Loading embedding model...")

    model = SentenceTransformer(MODEL_NAME)

    print("Model loaded successfully!")

    return model


# ==========================================
# CREATE FAISS INDEX
# ==========================================

def create_faiss_index(embeddings):

    dimension = embeddings.shape[1]

    index = faiss.IndexFlatIP(dimension)

    index.add(embeddings.astype("float32"))

    print("\nFAISS index created successfully!")

    print("Total vectors stored:", index.ntotal)

    return index


# ==========================================
# SAVE FAISS INDEX
# ==========================================

def save_faiss_index(index):

    faiss.write_index(index, "documents/faiss.index")

    print("FAISS index saved successfully!")


# ==========================================
# LOAD FAISS INDEX
# ==========================================

def load_faiss_index():

    index = faiss.read_index("documents/faiss.index")

    return index


# ==========================================
# SIMILARITY SEARCH
# ==========================================

def search_similar_chunks(question, model, index, chunks):

    question_embedding = model.encode(
        [question],
        convert_to_numpy=True,
        normalize_embeddings=True
    ).astype("float32")

    scores, indices = index.search(
        question_embedding,
        min(TOP_K, len(chunks))
    )

    results = []

    for score, idx in zip(scores[0], indices[0]):

        if idx == -1:
            continue

        results.append({

            "chunk": chunks[idx],

            "score": float(score)

        })

    return results


# ==========================================
# MAIN EXECUTION
# ==========================================

def main():

    # Step 1: Load PDF
    text = load_pdf(PDF_PATH)

    # Step 2: Create chunks
    chunks = create_chunks(text)

    # Step 3: Load embedding model
    model = load_embedding_model()

    # Step 4: Generate embeddings
    embeddings = model.encode(
        chunks,
        convert_to_numpy=True,
        normalize_embeddings=True
    ).astype("float32")

    # Step 5: Create FAISS index
    index = create_faiss_index(embeddings)

    # Step 6: Save index
    save_faiss_index(index)

    # Step 7: Test similarity search
    question = "What is the maternity leave duration?"

    results = search_similar_chunks(
        question,
        model,
        index,
        chunks
    )

    print("\n========== SEARCH RESULTS ==========")

    for result in results:

        print("\nSimilarity Score:", result["score"])

        print("Retrieved Chunk:", result["chunk"])


if __name__ == "__main__":
    main()