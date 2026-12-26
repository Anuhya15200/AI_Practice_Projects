import pymupdf
import os

PDF_PATH = "documents/employee-policy.pdf"


def load_pdf(file_path):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"PDF file not found: {file_path}")

    extracted_text = ""

    document = pymupdf.open(file_path)

    try:
        print(f"Total pages: {len(document)}")

        for page_number in range(len(document)):
            page = document[page_number]
            page_text = page.get_text("text")
            extracted_text += page_text + "\n"

            print(f"Successfully extracted page {page_number + 1}")

    finally:
        document.close()

    return extracted_text


def main():
    try:
        text = load_pdf(PDF_PATH)

        print("\n========== EXTRACTED PDF TEXT ==========\n")
        print(text)

        print("\nPDF loading completed successfully!")

    except FileNotFoundError as error:
        print(f"File Error: {error}")

    except Exception as error:
        print(f"Unexpected Error: {error}")


if __name__ == "__main__":
    main()