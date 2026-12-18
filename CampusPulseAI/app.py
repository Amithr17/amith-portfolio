from __future__ import annotations

import os
from datetime import date, timedelta

import streamlit as st
from dotenv import load_dotenv

from ai_engine import AIServiceError, analyse_topics, ask_grounded, grade_answer, make_quiz, make_study_plan, make_summary
from ingestion import chunk_text, extract_text
from retrieval import build_index, retrieve

load_dotenv()

st.set_page_config(page_title="CampusPulse AI", page_icon="🎓", layout="wide")
st.markdown(
    """
    <style>
    .stApp {background: #f5f7fb;}
    .block-container {max-width: 1240px; padding-top: 1.4rem; padding-bottom: 3rem;}
    .hero {padding: 1.7rem 1.9rem; border-radius: 18px; color: white;
           background: linear-gradient(115deg,#14213d,#315b91); margin-bottom: 1.2rem;}
    .hero h1 {color:white; margin:0; font-size:2.15rem;}
    .hero p {color:#e5edf8; margin:.4rem 0 0 0; font-size:1rem;}
    .small-note {color:#667085; font-size:.88rem;}
    </style>
    <div class="hero">
      <h1>🎓 CampusPulse AI</h1>
      <p>Smart Syllabus & Exam-Prep Assistant · Turn your course materials into a focused study workspace</p>
    </div>
    """,
    unsafe_allow_html=True,
)

for key, default in {
    "chunks": [], "index": None, "quiz": [], "upload_summary": [],
    "metrics": [], "last_processed": None,
}.items():
    if key not in st.session_state:
        st.session_state[key] = default

api_configured = bool(os.getenv("GROQ_API_KEY", "").strip())
with st.sidebar:
    st.header("CampusPulse status")
    if api_configured:
        st.success("Hosted AI connection is configured")
    else:
        st.warning("AI key is not configured yet")
    st.caption("No Ollama, LM Studio, local model downloads, or OpenAI API are used by this version.")
    st.markdown("**AI provider:** Groq Cloud")
    st.markdown(f"**Generation model:** `{os.getenv('GROQ_MODEL', 'openai/gpt-oss-20b')}`")
    st.divider()
    st.markdown("**Getting started**")
    st.markdown(
        "1. Upload syllabus / notes / PYQs.\n"
        "2. Process documents.\n"
        "3. Create the searchable index.\n"
        "4. Ask questions or generate exam-prep material."
    )
    st.caption("The app uses TF-IDF document search in Python and a hosted model for generation.")

if not api_configured:
    st.info(
        "Document upload and indexing are available. To enable AI-generated answers, summaries, quizzes, grading and study plans, "
        "set a Groq API key in Render → Environment as `GROQ_API_KEY`. For local testing, place it in a `.env` file."
    )

st.markdown("### Your study workspace")
tabs = st.tabs([
    "📁 Upload & Index", "💬 Ask CampusPulse", "📘 Summaries",
    "📝 Mock Exam", "📊 Topic Priority", "📅 Study Planner",
])


def needs_documents() -> bool:
    if not st.session_state.chunks:
        st.warning("Upload and process your syllabus or notes first.")
        return False
    if st.session_state.index is None:
        st.warning("Create the searchable index in Upload & Index first.")
        return False
    return True


def needs_ai() -> bool:
    if not api_configured:
        st.error("AI generation is not configured. Add GROQ_API_KEY to the service environment and restart the app.")
        return False
    return True


def show_sources(passages: list[dict]) -> None:
    with st.expander("View supporting document sections"):
        if not passages:
            st.write("No matching sections were found.")
        for passage in passages:
            meta = passage.get("metadata", {})
            location = f" · page {meta['page']}" if meta.get("page") else (f" · slide {meta['slide']}" if meta.get("slide") else "")
            st.caption(f"{passage.get('source', 'Unknown file')}{location} · relevance {passage.get('score', 0):.3f}")
            st.write(passage.get("text", ""))


with tabs[0]:
    st.subheader("Upload your study materials")
    st.write("Upload syllabus PDFs, lecture notes, presentations, question banks or previous-year question papers.")
    files = st.file_uploader(
        "Choose course documents", type=["pdf", "txt", "docx", "pptx"], accept_multiple_files=True,
        help="Scanned image-only PDFs need OCR; this version extracts selectable text.",
    )
    course = st.text_input("Course / subject name", placeholder="e.g. Artificial Intelligence")

    col_a, col_b = st.columns([1, 1])
    with col_a:
        process_clicked = st.button("Process documents", type="primary", disabled=not files, use_container_width=True)
    with col_b:
        clear_clicked = st.button("Clear current session", use_container_width=True)

    if clear_clicked:
        st.session_state.chunks = []
        st.session_state.index = None
        st.session_state.quiz = []
        st.session_state.upload_summary = []
        st.success("Current session cleared.")

    if process_clicked:
        collected = []
        file_summary = []
        with st.spinner("Extracting text and creating searchable sections..."):
            for uploaded_file in files:
                try:
                    raw_text = extract_text(uploaded_file.name, uploaded_file.getvalue())
                    new_chunks = chunk_text(raw_text, uploaded_file.name, course.strip() or "Unspecified course")
                    collected.extend(new_chunks)
                    file_summary.append({"name": uploaded_file.name, "sections": len(new_chunks), "characters": len(raw_text)})
                except Exception as exc:
                    st.warning(f"Could not process {uploaded_file.name}: {exc}")
        st.session_state.chunks = collected
        st.session_state.index = None
        st.session_state.quiz = []
        st.session_state.upload_summary = file_summary
        if collected:
            st.success(f"Processed {len(file_summary)} file(s) into {len(collected)} text sections.")
        else:
            st.error("No readable text was found. Check the uploaded files and try again.")

    if st.session_state.chunks:
        st.info(f"{len(st.session_state.chunks)} text sections are ready for indexing.")
        if st.button("Create searchable index", type="primary"):
            try:
                with st.spinner("Building a lightweight TF-IDF search index..."):
                    st.session_state.index = build_index(st.session_state.chunks)
                st.success(f"Search index created for {len(st.session_state.chunks)} sections. No local AI model is needed.")
            except Exception as exc:
                st.error(f"Could not create the index: {exc}")

        if st.session_state.upload_summary:
            st.markdown("#### Uploaded files")
            st.dataframe(st.session_state.upload_summary, use_container_width=True, hide_index=True)
        with st.expander("Preview extracted sections"):
            for number, chunk in enumerate(st.session_state.chunks[:30], start=1):
                meta = chunk.get("metadata", {})
                suffix = f" · page {meta['page']}" if meta.get("page") else ""
                st.caption(f"{number}. {chunk['source']}{suffix}")
                preview = chunk["text"][:500]
                st.write(preview + ("…" if len(chunk["text"]) > 500 else ""))
            if len(st.session_state.chunks) > 30:
                st.caption(f"Showing 30 of {len(st.session_state.chunks)} sections.")

with tabs[1]:
    st.subheader("Ask questions from your documents")
    question = st.text_area("Your question", placeholder="Explain Module 2 in simple words...", height=100)
    if st.button("Ask CampusPulse", type="primary"):
        if question.strip() and needs_documents() and needs_ai():
            passages = retrieve(question, st.session_state.chunks, st.session_state.index, top_k=6)
            try:
                with st.spinner("Finding supporting passages and preparing your answer..."):
                    answer = ask_grounded(question, passages)
                st.markdown(answer)
                show_sources(passages)
            except AIServiceError as exc:
                st.error(str(exc))
        elif not question.strip():
            st.warning("Enter a question first.")

with tabs[2]:
    st.subheader("Module-wise study summaries")
    topic = st.text_input("Module or topic", placeholder="e.g. Module 3 – Normalization")
    style = st.selectbox("Explanation style", ["Simple beginner-friendly explanation", "VTU exam-ready notes", "Concise revision notes", "Detailed explanation with examples"])
    if st.button("Generate summary", type="primary"):
        if not topic.strip():
            st.warning("Enter a module or topic.")
        elif needs_documents() and needs_ai():
            passages = retrieve(topic, st.session_state.chunks, st.session_state.index, top_k=7)
            try:
                with st.spinner("Preparing a source-grounded summary..."):
                    st.markdown(make_summary(topic, style, passages))
                show_sources(passages)
            except AIServiceError as exc:
                st.error(str(exc))

with tabs[3]:
    st.subheader("Create a practice test")
    col1, col2 = st.columns(2)
    with col1:
        quiz_topic = st.text_input("Topic / module", placeholder="e.g. Module 1")
    with col2:
        difficulty = st.selectbox("Difficulty", ["Mixed", "Easy", "Medium", "Hard"])
    count = st.slider("Number of questions", 3, 15, 5)
    if st.button("Generate mock exam", type="primary"):
        if not quiz_topic.strip():
            st.warning("Enter a topic or module.")
        elif needs_documents() and needs_ai():
            passages = retrieve(quiz_topic, st.session_state.chunks, st.session_state.index, top_k=8)
            try:
                with st.spinner("Generating questions from your uploaded material..."):
                    st.session_state.quiz = make_quiz(quiz_topic, difficulty, count, passages)
                st.success(f"Generated {len(st.session_state.quiz)} questions.")
            except AIServiceError as exc:
                st.error(str(exc))

    if st.session_state.quiz:
        st.markdown("#### Your practice questions")
        with st.form("quiz_form"):
            answers = []
            for number, item in enumerate(st.session_state.quiz, start=1):
                st.markdown(f"**Q{number}. {item['question']}**")
                if item["type"] == "mcq" and item["options"]:
                    answers.append(st.radio("Choose an answer", item["options"], key=f"quiz_{number}", index=None))
                else:
                    answers.append(st.text_area("Your answer", key=f"quiz_{number}", height=90))
            submitted = st.form_submit_button("Submit answers for evaluation")
        if submitted:
            if needs_ai():
                with st.spinner("Evaluating your answers..."):
                    for number, (item, answer) in enumerate(zip(st.session_state.quiz, answers), start=1):
                        try:
                            feedback = grade_answer(item, answer or "")
                            st.markdown(f"**Question {number} feedback**")
                            st.markdown(feedback)
                        except AIServiceError as exc:
                            st.error(str(exc))

with tabs[4]:
    st.subheader("Syllabus and PYQ topic prioritisation")
    st.write("Use syllabus and past-paper evidence to identify recurring topics. This is a study aid, not an exam prediction.")
    focus = st.text_input("Subject / syllabus scope", placeholder="e.g. Entire subject, all five modules")
    if st.button("Analyse topic priorities", type="primary"):
        if needs_documents() and needs_ai():
            query = focus or "syllabus modules topics previous year question papers"
            passages = retrieve(query, st.session_state.chunks, st.session_state.index, top_k=12)
            try:
                with st.spinner("Analysing the uploaded syllabus and available PYQ evidence..."):
                    st.markdown(analyse_topics(focus, passages))
                show_sources(passages)
            except AIServiceError as exc:
                st.error(str(exc))

with tabs[5]:
    st.subheader("Build a revision timetable")
    col1, col2, col3 = st.columns(3)
    with col1:
        exam_date = st.date_input("Exam date", value=date.today() + timedelta(days=7), min_value=date.today())
    with col2:
        hours = st.number_input("Study hours per day", min_value=1, max_value=16, value=3)
    with col3:
        subjects = st.text_input("Subject / modules", placeholder="Module 1, Module 2...")
    preferences = st.text_area("Weak topics or preferences (optional)", placeholder="I find Module 3 difficult. Keep the last day for revision.")
    if st.button("Create my study plan", type="primary"):
        if needs_documents() and needs_ai():
            query = subjects or "syllabus modules topics"
            passages = retrieve(query, st.session_state.chunks, st.session_state.index, top_k=10)
            try:
                with st.spinner("Building your revision plan..."):
                    st.markdown(make_study_plan(exam_date.isoformat(), int(hours), subjects, preferences, passages))
                show_sources(passages)
            except AIServiceError as exc:
                st.error(str(exc))

st.divider()
st.caption(
    "CampusPulse AI is an exam-preparation study aid. Search is performed using TF-IDF over uploaded materials; "
    "text generation is provided by the hosted Groq model. Verify important information against the official syllabus and faculty material. "
    "Uploaded files and their index are held in session memory and are cleared when the session or instance resets."
)
