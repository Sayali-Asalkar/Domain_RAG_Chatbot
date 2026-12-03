from langchain_text_splitters import RecursiveCharacterTextSplitter

def split_text_into_chunks(extracted_pages):

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=150,
        separators=["\n\n", "\n", " ", ""]
    )

    all_chunks = []

    for page in extracted_pages:

        chunks = text_splitter.split_text(page["text"])

        for chunk in chunks:

            all_chunks.append({
                "text": chunk,
                "page": page["page"],
                "source": page["source"]
            })

    return all_chunks