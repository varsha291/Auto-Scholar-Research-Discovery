from pathlib import Path
import html

import streamlit as st

from agents.retrieval_agent import get_research_papers
from agents.summary_agent import generate_literature_review
from utils.pdf_generator import generate_pdf_report
from utils.gemini_helper import generate_text


APP_DIR = Path(__file__).resolve().parent
STYLE_PATH = APP_DIR / "assets" / "style.css"


def load_css():
    if STYLE_PATH.exists():
        st.markdown(
            f"<style>{STYLE_PATH.read_text(encoding='utf-8')}</style>",
            unsafe_allow_html=True,
        )


def clean_html(value):
    if value is None:
        return ""
    return html.escape(str(value), quote=True)


def paper_card(paper, index):
    title = clean_html(paper.get("title", "Untitled"))
    authors = clean_html(", ".join(paper.get("authors", [])) or "Unknown")
    year = clean_html(paper.get("year") or "Unknown")
    citations = clean_html(paper.get("citations", 0))
    source = clean_html(paper.get("source", "Unknown"))
    url = clean_html(paper.get("url", ""))

    st.markdown('<div class="paper-card">', unsafe_allow_html=True)
    st.markdown(
        f'<div class="paper-title">{index}. {title}</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        f'<div class="paper-authors"><b>Authors:</b> {authors}</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        f"""
        <div class="badge-row">
            <span class="badge">Year: {year}</span>
            <span class="badge">Citations: {citations}</span>
            <span class="badge">Source: {source}</span>
        </div>
        """,
        unsafe_allow_html=True,
    )

    with st.expander("View Abstract"):
        st.write(paper.get("abstract", "Abstract not available."))

    if url:
        st.markdown(
            f'<a class="open-paper-link" href="{url}" target="_blank">Open Paper</a>',
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            '<div class="empty-url">Paper URL not available</div>',
            unsafe_allow_html=True,
        )

    st.markdown("</div>", unsafe_allow_html=True)


st.set_page_config(page_title="AutoScholar", page_icon="AS", layout="wide")
load_css()

st.sidebar.title("AutoScholar")
st.sidebar.caption("Research discovery workspace")
st.sidebar.markdown("### Current workflow")
st.sidebar.markdown("1. Enter Topic")
st.sidebar.markdown("2. Retrieve Papers")
st.sidebar.markdown("3. Generate Review")
st.sidebar.markdown("4. Download Report")
st.sidebar.info("Live API may temporarily use fallback data when rate-limited.")

st.markdown(
    """
    <div class="autoscholar-navbar">
        <div>
            <div class="brand-title">AutoScholar</div>
            <div class="brand-subtitle">AI-Powered Research Discovery and Literature Review</div>
        </div>
        <div class="nav-links">Discover Papers | AI Review | Export Report</div>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <section class="hero">
        <h1>Discover research. Understand faster.</h1>
        <p>Search scholarly papers and generate AI-powered literature reviews in minutes.</p>
    </section>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="search-card">
        <div class="section-kicker">Research Discovery</div>
        <div class="section-title">Search for scholarly papers</div>
        <div class="section-copy">Enter a topic to retrieve five papers for analysis.</div>
    </div>
    """,
    unsafe_allow_html=True,
)

topic = st.text_input(
    "Research topic",
    placeholder="Example: agentic AI for research discovery",
    label_visibility="collapsed",
)

if st.button("Fetch Papers", type="primary"):
    if not topic.strip():
        st.warning("Please enter a research topic.")
    else:
        with st.spinner("Fetching papers from Semantic Scholar..."):
            papers = get_research_papers(topic.strip(), max_results=5)

        st.session_state["papers"] = papers
        st.session_state["topic"] = topic.strip()
        st.session_state["literature_review"] = ""
        st.session_state["chat_history"] = []

papers = st.session_state.get("papers", [])
selected_topic = st.session_state.get("topic", topic.strip())
literature_review = st.session_state.get("literature_review", "")

st.session_state.setdefault("chat_history", [])

if papers:
    paper_context = []
    for index, paper in enumerate(papers, start=1):
        paper_context.append(
            f"Paper {index}: {paper.get('title', 'Untitled')}\n"
            f"Authors: {', '.join(paper.get('authors', []))}\n"
            f"Abstract: {paper.get('abstract', 'No abstract available.')}"
        )

    st.sidebar.markdown("### AI Assistant")
    st.sidebar.caption("Chat with Gemini about this research topic")

    for message in st.session_state.chat_history[-4:]:
        role = "You" if message["role"] == "user" else "Gemini"
        st.sidebar.markdown(f"**{role}:** {message['content']}")

    sidebar_question = st.sidebar.chat_input("Ask about the papers...")

    if sidebar_question:
        st.session_state.chat_history.append(
            {"role": "user", "content": sidebar_question}
        )

        prompt = f"""
You are an academic AI research assistant for the topic: "{selected_topic}".
Answer the user's question accurately and concisely.
Use the retrieved paper information and literature review as context.
Clearly distinguish between evidence supported by the papers and general knowledge.

Retrieved papers:
{chr(10).join(paper_context)}

Literature review:
{literature_review or 'Not generated yet.'}

Recent conversation:
{chr(10).join(f"{message['role']}: {message['content']}" for message in st.session_state.chat_history)}

User question:
{sidebar_question}
""".strip()

        with st.spinner("Gemini is answering..."):
            answer = generate_text(prompt)

        st.session_state.chat_history.append(
            {"role": "assistant", "content": answer}
        )
        st.rerun()
else:
    st.sidebar.markdown("### AI Assistant")
    st.sidebar.caption("Fetch papers first to start chatting with Gemini.")

if papers:
    using_demo_dataset = any(
        paper.get("source") == "Demo Dataset"
        for paper in papers
    )

    if using_demo_dataset:
        st.info(
            "Live paper API is temporarily rate-limited. Showing the built-in "
            "demo dataset so analysis can continue."
        )

    papers_tab, review_tab, assistant_tab, export_tab = st.tabs(
        ["Retrieved Papers", "AI Literature Review", "AI Assistant", "Export Report"]
    )

    with papers_tab:
        st.markdown(
            '<div class="section-title">Retrieved Research Papers</div>',
            unsafe_allow_html=True,
        )
        for index, paper in enumerate(papers, start=1):
            paper_card(paper, index)

    with review_tab:
        st.markdown(
            '<div class="section-title">AI Literature Review</div>',
            unsafe_allow_html=True,
        )
        if st.button("Generate Literature Review", type="primary"):
            with st.spinner("Generating literature review with Gemini..."):
                literature_review = generate_literature_review(selected_topic, papers)

            st.session_state["literature_review"] = literature_review

        if literature_review:
            st.markdown('<div class="review-card">', unsafe_allow_html=True)
            st.write(literature_review)
            st.markdown("</div>", unsafe_allow_html=True)
        else:
            st.info("Generate the AI literature review to unlock report export.")

    with assistant_tab:
        st.markdown(
            '<div class="section-title">AI Assistant</div>',
            unsafe_allow_html=True,
        )
        st.caption(
            "Ask questions about the selected topic, retrieved papers, or the generated literature review."
        )

        if "chat_history" not in st.session_state:
            st.session_state.chat_history = []

        for message in st.session_state.chat_history:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        if st.button("Clear Chat"):
            st.session_state.chat_history = []
            st.rerun()

        st.info("Use the AI Assistant chat box in the left sidebar to ask questions.")

    with export_tab:
        st.markdown(
            '<div class="section-title">Export Report</div>',
            unsafe_allow_html=True,
        )
        st.markdown(
            """
            <div class="export-card">
                Download a PDF report containing the retrieved papers and AI literature review.
            </div>
            """,
            unsafe_allow_html=True,
        )

        if literature_review:
            pdf_bytes = generate_pdf_report(selected_topic, papers, literature_review)
            st.download_button(
                label="Download PDF Report",
                data=pdf_bytes,
                file_name="AutoScholar_Research_Report.pdf",
                mime="application/pdf",
            )
        else:
            st.info("Generate a literature review before downloading the PDF report.")

elif st.session_state.get("papers") == [] and st.session_state.get("topic"):
    st.info("No papers found. Try a different research topic.")
