
import os
import requests
import streamlit as st


# ==========================================
# CONFIGURATION
# ==========================================

API_URL = os.getenv(
    "API_URL",
    "http://127.0.0.1:8000"
).rstrip("/")

st.set_page_config(
    page_title="AI Intelligence Hub",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ==========================================
# API COMMUNICATION
# ==========================================

def get_database_stats():

    response = requests.get(
        f"{API_URL}/stats",
        timeout=10
    )

    response.raise_for_status()

    return response.json()


def ask_backend(payload):

    response = requests.post(
        f"{API_URL}/ask",
        json=payload,
        timeout=120
    )

    response.raise_for_status()

    return response.json()


# ==========================================
# INITIALIZE SESSION
# ==========================================

if "messages" not in st.session_state:

    st.session_state.messages = []


# Connect to backend
try:

    stats = get_database_stats()

except requests.RequestException:

    st.error("Unable to connect to the FastAPI backend.")

    st.info(
        "Make sure the FastAPI server is running "
        "on port 8000."
    )

    st.stop()


# ==========================================
# SIDEBAR FILTERS
# ==========================================

with st.sidebar:

    st.title("Search Settings")

    st.caption("Customize your AI knowledge search.")

    source = st.selectbox(
        "Information source",
        [
            "All sources",
            "OpenAI",
            "Google AI",
            "Hugging Face",
            "arXiv"
        ]
    )

    document_type = st.selectbox(
        "Document type",
        ["All types", "News", "Research"]
    )

    date_options = {
        "Any date": None,
        "Last 3 days": 3,
        "Last 7 days": 7,
        "Last 14 days": 14,
        "Last 30 days": 30,
        "Last 90 days": 90
    }

    publication_period = st.selectbox(
        "Publication period",
        list(date_options.keys())
    )

    top_k = st.slider(
        "Number of retrieved chunks",
        min_value=1,
        max_value=10,
        value=5
    )

    st.divider()

    if st.button("Clear chat", width="stretch"):

        st.session_state.messages = []

    st.divider()

    st.subheader("Technology Stack")

    st.caption(
        "FastAPI | Gemini | LangChain | ChromaDB | "
        "Sentence Transformers | SQLite"
    )

    st.success("Backend connected")


# ==========================================
# DASHBOARD
# ==========================================

st.title("AI Intelligence Hub")

st.caption(
    "An intelligent assistant for AI news, "
    "technology and research papers."
)

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Total documents",
    stats["total_documents"]
)

col2.metric(
    "AI news",
    stats["total_news"]
)

col3.metric(
    "Research papers",
    stats["total_research"]
)

col4.metric(
    "Stored vectors",
    stats["stored_vectors"]
)

st.divider()


# ==========================================
# DISPLAY SOURCES
# ==========================================

def display_sources(sources, message_index):

    if not sources:
        return

    with st.expander(
        f"Retrieved sources ({len(sources)})"
    ):

        for index, item in enumerate(sources, start=1):

            st.text(f"[{index}] {item['title']}")

            st.caption(
                f"Source: {item['source']} | "
                f"Type: {item['type']}"
            )

            st.caption(
                f"Published: "
                f"{item['published_utc'] or 'Unknown'}"
            )

            st.caption(
                f"Cosine similarity: "
                f"{item['similarity_score']:.4f}"
            )

            st.text(item["text"])

            url = item["link"]

            if url.startswith(("https://", "http://")):

                st.link_button(
                    f"Open source [{index}]",
                    url,
                    key=f"source_{message_index}_{index}"
                )

            st.divider()


# ==========================================
# CHAT HISTORY
# ==========================================

for message_index, message in enumerate(
    st.session_state.messages
):

    with st.chat_message(message["role"]):

        st.markdown(message["content"])

        if message["role"] == "assistant":

            display_sources(
                message.get("sources", []),
                message_index
            )


# ==========================================
# USER QUESTION
# ==========================================

question = st.chat_input(
    "Ask anything about AI news and research..."
)

if question and question.strip():

    question = question.strip()

    st.session_state.messages.append({
        "role": "user",
        "content": question
    })

    with st.chat_message("user"):

        st.write(question)

    with st.chat_message("assistant"):

        try:

            payload = {
                "question": question,

                "source": (
                    None
                    if source == "All sources"
                    else source
                ),

                "document_type": (
                    None
                    if document_type == "All types"
                    else document_type.lower()
                ),

                "days": date_options[
                    publication_period
                ],

                "top_k": top_k
            }

            with st.spinner(
                "Searching and generating answer..."
            ):

                response = ask_backend(payload)

            answer = response["answer"]

            sources = response["sources"]

            st.markdown(answer)

            display_sources(
                sources,
                len(st.session_state.messages)
            )

            st.session_state.messages.append({
                "role": "assistant",
                "content": answer,
                "sources": sources
            })

        except requests.Timeout:

            st.error("The backend request timed out.")

        except requests.HTTPError as error:

            st.error(
                f"Backend returned HTTP "
                f"{error.response.status_code}."
            )

        except requests.RequestException:

            st.error(
                "Unable to communicate with the backend."
            )
