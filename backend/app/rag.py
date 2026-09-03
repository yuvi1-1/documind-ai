from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter


def load_pdf(file_path):
    reader = PdfReader(file_path)

    text = ""

    for page in reader.pages:
        page_text = page.extract_text()

        if page_text:
            text += page_text + "\n"

    return text


def split_text(text):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    return splitter.split_text(text)


if __name__ == "__main__":

    text = load_pdf("documents/Concepts.pdf")

    print("Characters extracted:", len(text))

    chunks = split_text(text)

    print("Number of chunks:", len(chunks))

    print("\nFirst chunk:\n")
    print(chunks[0])