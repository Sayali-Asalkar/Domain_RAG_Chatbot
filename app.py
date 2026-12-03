import streamlit as st

from document_loader import extract_text_from_pdf
from text_chunker import split_text_into_chunks
from vector_store import create_vector_store, search_vector_store
from llm import generate_answer

# PAGE CONFIGURATION
LOGO_PATH = "assets/documind_logo.png"

st.set_page_config(
    page_title="DocuMind",
    page_icon=LOGO_PATH,
    layout="wide"
)

SIMILARITY_THRESHOLD = 0.35

# SESSION STATE
defaults = {
    "index": None,
    "chunks": [],
    "messages": [],
    "processed_documents": []
}

for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

# CUSTOM CSS
st.markdown("""
<style>

/* Main page */
.block-container {
    padding-top: 1.5rem !important;
    padding-bottom: 5rem !important;
    max-width: 1050px;
}

/* Sidebar */
[data-testid="stSidebar"] {
    border-right: 1px solid rgba(128, 128, 128, 0.18);
}

[data-testid="stSidebar"] .block-container {
    padding-top: 0.3rem !important;
    padding-bottom: 4.5rem !important;
}

/* Sidebar spacing */
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] {
    gap: 0.2rem !important;
}

[data-testid="stSidebar"] hr {
    margin-top: 0.3rem !important;
    margin-bottom: 0.3rem !important;
}

/* Sidebar section labels */
.section-label {
    font-size: 0.78rem;
    font-weight: 650;
    opacity: 0.65;
    margin-top: 0.3rem;
    margin-bottom: 0.5rem;
    text-transform: uppercase;
    letter-spacing: 0.7px;
}

/* Sidebar document names */
.document-name {
    font-size: 0.84rem;
    padding: 0.45rem 0.2rem;
    overflow-wrap: anywhere;
    opacity: 0.85;
}

/* Fixed sidebar footer */
.sidebar-footer {
    position: fixed;
    bottom: 0;
    left: 0;
    width: 21rem;
    box-sizing: border-box;
    padding: 14px 16px;
    font-size: 0.75rem;
    opacity: 0.7;
    background: var(--secondary-background-color);
    border-top: 1px solid rgba(128, 128, 128, 0.2);
    z-index: 999;
}

/* Main heading */
.app-title {
    font-size: 2rem;
    font-weight: 750;
    letter-spacing: -1px;
    margin: 0;
    padding: 0;
    line-height: 1.2;
}

/* Main subtitle */
.app-subtitle {
    font-size: 0.95rem;
    opacity: 0.65;
    margin-top: 0.45rem;
    margin-bottom: 1.5rem;
}

/* Welcome screen */
.welcome-container {
    text-align: center;
    padding-top: 0;
    padding-bottom: 0;
}

.welcome-icon {
    font-size: 2.8rem;
    margin-bottom: 0;
}

.welcome-title {
    font-size: 1.8rem;
    font-weight: 700;
    letter-spacing: -0.6px;
    margin-bottom: 0.5rem;
}

.welcome-text {
    font-size: 0.95rem;
    opacity: 0.65;
    max-width: 480px;
    margin: auto;
    line-height: 1.6;
}

/* Buttons */
.stButton > button {
    border-radius: 9px;
    min-height: 2.5rem;
}

/* Chat messages */
[data-testid="stChatMessage"] {
    border-radius: 12px;
    padding: 0.8rem 1rem;
}

/* Chat input */
[data-testid="stChatInput"] {
    border-radius: 14px;
}

/* Dividers */
hr {
    opacity: 0.18;
}

/* Light theme */
@media (prefers-color-scheme: light) {
    .app-title, .welcome-title {
        color: #172033;
    }

    .welcome-icon {
        color: #2563EB;
    }
}

/* Dark theme */
@media (prefers-color-scheme: dark) {
    .app-title, .welcome-title {
        color: #9c9c9c;
    }

    .welcome-icon {
        color: #60A5FA;
    }
}

/* Spacing in the documents section */
.section-label {
    margin-bottom: 0.7rem;
}

[data-testid="stSidebar"] [data-testid="stExpander"] {
    margin-bottom: 0.4rem;
}

[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
    margin-top: 0.3rem;
}

/* Space after New Chat button */
[data-testid="stSidebar"] .stButton {
    margin-bottom: 0.5rem;
}

</style>
""", unsafe_allow_html=True)

# NEW CHAT CONFIRMATION
@st.dialog("Start a new chat?")
def confirm_new_chat():

    st.write(
        "Your current conversation will be deleted. "
        "Your processed PDF documents will remain available."
    )

    col1, col2 = st.columns(2)

    with col1:
        if st.button("Cancel", use_container_width=True):
            st.rerun()

    with col2:
        if st.button(
            "Start new chat",
            type="primary",
            use_container_width=True
        ):
            st.session_state.messages = []
            st.rerun()

# SIDEBAR
with st.sidebar:

    # Brand logo (contains the DocuMind name)
    st.image(LOGO_PATH, width=190)

    # New chat
    if st.button("＋  New Chat", use_container_width=True):
        confirm_new_chat()

    st.divider()

    # Document upload
    st.markdown(
        '<div class="section-label">Your documents</div>',
        unsafe_allow_html=True
    )

    with st.expander("＋ Upload PDF", expanded=False):

        uploaded_files = st.file_uploader(
            "Select PDF files",
            type=["pdf"],
            accept_multiple_files=True,
            key="pdf_uploader"
        )

        process_button = st.button(
            "Process documents",
            type="primary",
            use_container_width=True,
            disabled=not uploaded_files
        )

        if process_button and uploaded_files:

            all_pages = []
            successful_documents = []

            # Reset previous document data
            st.session_state.index = None
            st.session_state.chunks = []
            st.session_state.messages = []
            st.session_state.processed_documents = []

            progress = st.progress(0)
            status = st.empty()

            for i, pdf_file in enumerate(uploaded_files):

                try:
                    status.write(f"Reading {pdf_file.name}...")

                    pages = extract_text_from_pdf(
                        pdf_file,
                        source_name=pdf_file.name
                    )

                    all_pages.extend(pages)
                    successful_documents.append(pdf_file.name)

                except Exception as e:
                    st.error(
                        f"Could not process {pdf_file.name}: {e}"
                    )

                progress.progress(
                    (i + 1) / len(uploaded_files)
                )

            if all_pages:

                try:
                    status.write(
                        "Creating searchable document index..."
                    )

                    chunks = split_text_into_chunks(all_pages)

                    if not chunks:
                        raise ValueError(
                            "No text chunks were created."
                        )

                    index, chunks = create_vector_store(chunks)

                    st.session_state.index = index
                    st.session_state.chunks = chunks
                    st.session_state.processed_documents = (
                        successful_documents
                    )

                    status.empty()
                    progress.empty()

                    st.success(
                        f"{len(successful_documents)} "
                        "document(s) processed."
                    )

                except Exception as e:
                    status.empty()
                    progress.empty()
                    st.error(f"Processing failed: {e}")

            else:
                status.empty()
                progress.empty()

                st.error(
                    "No valid PDF documents were processed."
                )

    # Processed documents
    if st.session_state.processed_documents:

        st.markdown(
            '<div class="section-label">Processed files</div>',
            unsafe_allow_html=True
        )

        for document in st.session_state.processed_documents:

            st.markdown(
                f'<div class="document-name">📄 {document}</div>',
                unsafe_allow_html=True
            )

    else:
        st.caption("No documents uploaded yet.")

    # Fixed footer
    st.markdown("""
    <div class="sidebar-footer">
        DocuMind · PDF Question Answering
    </div>
    """, unsafe_allow_html=True)

# MAIN HEADER
st.markdown(
    '<h1 class="app-title">DocuMind</h1>',
    unsafe_allow_html=True
)

st.markdown(
    '<p class="app-subtitle">'
    'Your personal assistant for understanding PDF documents.'
    '</p>',
    unsafe_allow_html=True
)

st.divider()

# WELCOME SCREEN
if not st.session_state.messages:

    if st.session_state.index is None:

        st.markdown("""
        <div class="welcome-container">
            <div class="welcome-icon">✦</div>
            <div class="welcome-title">
                What would you like to learn?
            </div>
            <div class="welcome-text">
                Upload your PDF documents using the sidebar.
                Once processed, ask questions and get answers
                based on your documents.
            </div>
        </div>
        """, unsafe_allow_html=True)

    else:
        st.markdown("""
        <div class="welcome-container">
            <div class="welcome-icon">✦</div>
            <div class="welcome-title">
                Your documents are ready!
            </div>
            <div class="welcome-text">
                Ask a question about your uploaded documents
                to get started.
            </div>
        </div>
        """, unsafe_allow_html=True)



# DISPLAY CHAT HISTORY
for message in st.session_state.messages:

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if (
            message["role"] == "assistant"
            and message.get("sources")
        ):

            with st.expander("📚 View sources"):

                for source in message["sources"]:

                    st.markdown(
                        f"**{source['source']}** "
                        f"· Page {source['page']}"
                    )

# CHAT INPUT AND RESPONSE
question = st.chat_input(
    "Ask anything about your documents..."
)

if question:

    if st.session_state.index is None:

        st.warning(
            "Please upload and process your PDF documents first."
        )

    else:

        # Save user question
        st.session_state.messages.append({
            "role": "user",
            "content": question
        })

        with st.chat_message("user"):
            st.markdown(question)

        # Generate assistant response
        with st.chat_message("assistant"):

            try:

                with st.spinner("Searching your documents..."):

                    retrieved_chunks = search_vector_store(
                        question,
                        st.session_state.index,
                        st.session_state.chunks,
                        top_k=3
                    )

                    if (
                        not retrieved_chunks
                        or max(
                            chunk["similarity"]
                            for chunk in retrieved_chunks
                        ) < SIMILARITY_THRESHOLD
                    ):

                        answer = (
                            "I could not find this information "
                            "in the uploaded documents."
                        )

                        sources = []

                    else:

                        answer = generate_answer(
                            question,
                            retrieved_chunks
                        )

                        sources = retrieved_chunks

                st.markdown(answer)

                if sources:

                    with st.expander("📚 View sources"):

                        for source in sources:

                            st.markdown(
                                f"**{source['source']}** "
                                f"· Page {source['page']}"
                            )

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": answer,
                    "sources": sources
                })

            except Exception as e:
                
                error_message = (
                    f"An error occurred while generating "
                    f"the answer: {e}"
                )

                st.error(error_message)

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": error_message,
                    "sources": []
                })