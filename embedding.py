from sentence_transformers import SentenceTransformer
import numpy as np

from ingestion import load_pdf
from chunking import create_chunks


# ==========================================
# CONFIGURATION
# ==========================================

MODEL_NAME = "all-MiniLM-L6-v2"

PDF_PATH = "documents/employee-policy.pdf"


# ==========================================
# LOAD EMBEDDING MODEL
# ==========================================

def load_embedding_model():

    print("Loading embedding model...")

    model = SentenceTransformer(MODEL_NAME)

    print("Embedding model loaded successfully!")

    return model


# ==========================================
# GENERATE EMBEDDINGS
# ==========================================

def generate_embeddings(chunks, model):

    print("\nGenerating embeddings...")

    embeddings = model.encode(
        chunks,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    return embeddings


# ==========================================
# MAIN EXECUTION
# ==========================================

def main():

    # Step 1: Load PDF
    text = load_pdf(PDF_PATH)

    # Step 2: Create chunks
    chunks = create_chunks(text)

    print(f"\nTotal chunks: {len(chunks)}")

    # Step 3: Load embedding model
    model = load_embedding_model()

    # Step 4: Generate embeddings
    embeddings = generate_embeddings(chunks, model)

    # Step 5: Display results
    print("\n========== EMBEDDING RESULTS ==========")

    print("Embedding shape:", embeddings.shape)

    print("Number of chunks:", len(chunks))

    print("Vector dimensions:", embeddings.shape[1])

    print("\nFirst chunk:")
    print(chunks[0])

    print("\nFirst embedding:")
    print(embeddings[0])

    # Step 6: Save embeddings
    np.save("documents/embeddings.npy", embeddings)

    print("\nEmbeddings saved successfully!")


if __name__ == "__main__":
    main()