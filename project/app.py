import streamlit as st
import os
from agentic_rag import agentic_rag
# ==========================================
# PAGE CONFIG
# ==========================================

st.set_page_config(
    page_title="AI Document Reader",
    page_icon="📚",
    layout="wide"
)

DOCUMENT_FOLDER = "documents"
os.makedirs(DOCUMENT_FOLDER, exist_ok=True)

# ==========================================
# SIDEBAR
# ==========================================

with st.sidebar:

    st.title("📚 AI Document Reader")

    st.markdown("---")

    uploaded_files = st.file_uploader(
        "Upload Documents",
        accept_multiple_files=True,
        type=[
            "pdf",
            "docx",
            "txt",
            "jpg",
            "jpeg",
            "png"
        ]
    )

    if uploaded_files:

        for uploaded_file in uploaded_files:

            save_path = os.path.join(
                DOCUMENT_FOLDER,
                uploaded_file.name
            )

            with open(save_path, "wb") as f:
                f.write(uploaded_file.getbuffer())

        st.success("Files Uploaded Successfully")

    st.markdown("---")

    st.subheader("Uploaded Files")

    files = os.listdir(DOCUMENT_FOLDER)

    if files:
        for file_name in files:
            st.write(f"📄 {file_name}")
    else:
        st.info("No files uploaded")

# ==========================================
# MAIN PAGE
# ==========================================

st.title("🤖 AI Document Reader")

st.caption(
    "Upload documents and ask questions"
)

# ==========================================
# CHAT HISTORY
# ==========================================

if "messages" not in st.session_state:
    st.session_state.messages = []

for msg in st.session_state.messages:

    with st.chat_message(msg["role"]):

        st.markdown(msg["content"])

# ==========================================
# CHAT INPUT
# ==========================================

question = st.chat_input(
    "Ask your document..."
)

if question:

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):

        with st.spinner("Processing..."):

            # Get full response from agentic_rag
            answer, sources, timing, route = agentic_rag(question)

            # Fix markdown/newline rendering
            answer = answer.replace("\\n", "\n")

            # Display answer
            st.markdown(answer)

            # Optional: Show response details
            with st.expander("📊 Response Details"):

                st.write(f"**Route:** {route}")
                st.write(f"**Response Time:** {timing} seconds")

                if sources:

                    st.write("**Sources:**")

                    shown = set()

                    for src in sources:

                        key = (
                            src["file_name"],
                            src["chunk_id"]
                        )

                        if key not in shown:

                            shown.add(key)

                            st.write(
                                f"📄 {src['file_name']} "
                                f"(Chunk {src['chunk_id']})"
                            )

            # Save only answer to chat history
            st.session_state.messages.append({
                "role": "assistant",
                "content": answer
            })

# ==========================================
# FOOTER
# ==========================================

st.markdown("---")

st.caption(
    "AI Document Reader | Llama3 + FAISS + OCR"
)