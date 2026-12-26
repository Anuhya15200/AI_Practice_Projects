from ingestion import load_pdf

CHUNK_SIZE = 100
CHUNK_OVERLAP = 20
PDF_PATH = "documents/employee-policy.pdf"

def create_chunks(text):
    words = text.split()

    chunks = []

    start = 0

    while start < len(words):

        end = start + CHUNK_SIZE

        chunk = " ".join(words[start:end])

        chunks.append(chunk)

        start += CHUNK_SIZE - CHUNK_OVERLAP

    return chunks

def main():
    # Step 1: Load PDF text
    text = load_pdf(PDF_PATH)

    # Step 2: Create chunks
    chunks = create_chunks(text)

    # Step 3: Display chunks
    print("\n========== CHUNKING RESULTS ==========\n")

    print(f"Total words: {len(text.split())}")

    print(f"Total chunks: {len(chunks)}")

    for index, chunk in enumerate(chunks):

        print(f"\n========== CHUNK {index + 1} ==========\n")

        print(chunk)

if __name__=="__main__":
    main()