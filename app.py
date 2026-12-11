import json
import os

import streamlit as st
from dotenv import load_dotenv
from google import genai
from pypdf import PdfReader
from streamlit.errors import StreamlitSecretNotFoundError

from scoring import analyze_resume

load_dotenv()


def get_setting(name: str, default: str = "") -> str:
    try:
        return st.secrets.get(name, os.getenv(name, default))
    except StreamlitSecretNotFoundError:
        return os.getenv(name, default)


API_KEY = get_setting("GEMINI_API_KEY")
MODEL = get_setting("GEMINI_MODEL", "gemini-2.5-flash")

GEMINI_PROMPT = """You are an expert technical recruiter and ATS analyzer.
Analyze this resume against the job description below.

Return ONLY valid JSON with exactly these keys:
{{
  "ats_score": <integer 0-100>,
  "summary": "<2-3 sentence overall verdict>",
  "strengths": ["..."],
  "weaknesses": ["..."],
  "missing_keywords": ["..."],
  "suggestions": ["<specific, actionable rewrite or addition>"],
  "suitable_roles": ["..."]
}}

RESUME:
{resume}

JOB DESCRIPTION:
{job_description}
"""


def extract_text(pdf_file) -> str:
    reader = PdfReader(pdf_file)
    return "\n".join(page.extract_text() or "" for page in reader.pages)


@st.cache_resource
def get_gemini_client(api_key: str):
    return genai.Client(api_key=api_key)


def analyze_with_gemini(resume: str, job_description: str) -> dict:
    client = get_gemini_client(API_KEY)
    prompt = GEMINI_PROMPT.format(
        resume=resume,
        job_description=job_description or "No job description provided.",
    )
    response = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config={"response_mime_type": "application/json"},
    )
    return json.loads(response.text)


def show_list(title: str, items: list):
    with st.container(border=True):
        st.subheader(title)
        if items:
            for item in items:
                st.markdown(f"- {item}")
        else:
            st.caption("No items reported.")


st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon=":material/description:",
    layout="wide",
)

with st.sidebar:
    st.header("Resume Analyzer", icon=":material/description:")
    st.caption("Local matching and optional Gemini AI")
    st.write("")
    st.markdown("### Analysis setup")
    st.success("Runs locally", icon=":material/check_circle:")
    if API_KEY:
        st.success("Gemini available", icon=":material/smart_toy:")
        st.caption(f"Model: {MODEL}")
    else:
        st.info("Gemini optional", icon=":material/smart_toy:")
        st.caption("Configure GEMINI_API_KEY in app secrets for AI analysis.")
    st.write("")
    st.caption("Method: skills + keyword matching + TF-IDF")

st.title("AI Resume Analyzer", icon=":material/description:")
st.caption("Upload a resume and compare it with a target role.")

with st.container(border=True):
    upload_col, jd_col = st.columns(2)
    with upload_col:
        pdf = st.file_uploader(
            "Resume PDF",
            type="pdf",
            key="resume_pdf",
            help="Upload a PDF with a selectable text layer.",
        )
        if pdf:
            st.caption(f":material/check_circle: {pdf.name}")

    with jd_col:
        jd = st.text_area(
            "Job description",
            height=220,
            key="job_description",
            placeholder="Paste the job description to tailor the analysis...",
        )

    analyze_clicked = st.container(horizontal=True, horizontal_alignment="right").button(
        "Analyze resume",
        icon=":material/analytics:",
        type="primary",
        key="analyze_resume",
        disabled=pdf is None,
        width="stretch",
    )

if analyze_clicked:
    resume_text = extract_text(pdf)
    if not resume_text.strip():
        st.error(
            "Couldn't read text from this PDF. It may be a scanned image.",
            icon=":material/document_scanner:",
        )
    else:
        st.session_state.pop("gemini_result", None)
        with st.spinner("Running local resume analysis..."):
            try:
                result = analyze_resume(resume_text, jd.strip())
                st.session_state["analysis_result"] = result
                st.session_state["resume_text"] = resume_text
            except Exception as e:
                st.error(f"Analysis failed: {e}", icon=":material/error:")

if st.session_state.get("analysis_result"):
    result = st.session_state["analysis_result"]
    resume_text = st.session_state.get("resume_text", "")

    score = max(0, min(100, int(result.get("ats_score", 0))))
    st.write("")
    score_col, summary_col = st.columns([1, 3])
    with score_col:
        st.metric("ATS score", f"{score}/100", border=True)
        st.progress(score / 100)
    with summary_col:
        st.subheader("Overall assessment")
        st.write(result.get("summary", "No summary was returned."))

    breakdown = result.get("score_breakdown", {})
    if breakdown:
        skill_col, keyword_col, similarity_col = st.columns(3)
        skill_col.metric("Skill match", f"{breakdown.get('skill_match', 0)}%", border=True)
        keyword_col.metric("Keyword match", f"{breakdown.get('keyword_match', 0)}%", border=True)
        similarity_col.metric(
            "Text similarity",
            f"{breakdown.get('text_similarity', 0)}%",
            border=True,
        )

    ai_tab, local_tab = st.tabs(["Gemini AI analysis", "Local analysis"])

    with ai_tab:
        if not API_KEY:
            st.info(
                "Configure GEMINI_API_KEY in app secrets, then restart the app.",
                icon=":material/key:",
            )
        else:
            ask_gemini = st.button(
                "Ask Gemini AI",
                icon=":material/smart_toy:",
                key="ask_gemini",
                disabled=not resume_text,
                width="stretch",
            )
            if ask_gemini:
                with st.spinner("Gemini is analyzing the resume..."):
                    try:
                        gemini_result = analyze_with_gemini(resume_text, jd.strip())
                        st.session_state["gemini_result"] = gemini_result
                    except Exception as e:
                        st.error(f"Gemini analysis failed: {e}", icon=":material/error:")

    with local_tab:
        overview_tab, actions_tab, source_tab = st.tabs(
            ["Overview", "Action plan", "Resume text"],
        )
        with overview_tab:
            left, right = st.columns(2)
            with left:
                show_list("Strengths", result.get("strengths"))
                show_list("Missing keywords", result.get("missing_keywords"))
            with right:
                show_list("Areas to improve", result.get("weaknesses"))
                show_list("Suitable roles", result.get("suitable_roles"))
        with actions_tab:
            show_list("Suggestions", result.get("suggestions"))
        with source_tab:
            with st.expander("Extracted resume text", expanded=False):
                st.text(resume_text)

    if st.session_state.get("gemini_result"):
        gemini_result = st.session_state["gemini_result"]
        st.subheader("Gemini AI report")
        gemini_score = max(0, min(100, int(gemini_result.get("ats_score", 0))))
        gemini_score_col, gemini_summary_col = st.columns([1, 3])
        with gemini_score_col:
            st.metric("Gemini ATS score", f"{gemini_score}/100", border=True)
            st.progress(gemini_score / 100)
        with gemini_summary_col:
            st.subheader("Overall assessment")
            st.write(gemini_result.get("summary", "No summary was returned."))

        gemini_overview, gemini_actions = st.tabs(["Overview", "Action plan"])
        with gemini_overview:
            left, right = st.columns(2)
            with left:
                show_list("Strengths", gemini_result.get("strengths"))
                show_list("Missing keywords", gemini_result.get("missing_keywords"))
            with right:
                show_list("Areas to improve", gemini_result.get("weaknesses"))
                show_list("Suitable roles", gemini_result.get("suitable_roles"))
        with gemini_actions:
            show_list("Suggestions", gemini_result.get("suggestions"))
