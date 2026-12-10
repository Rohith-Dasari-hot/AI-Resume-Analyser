import json
import os

import streamlit as st
from dotenv import load_dotenv
from google import genai
from pypdf import PdfReader

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL = (os.getenv("GEMINI_MODEL") or "gemini-3.5-flash-lite").strip().strip('"')
PROMPT = """You are an expert technical recruiter and ATS (Applicant Tracking System).
Analyze the resume below{jd_clause}.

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
{jd_block}
"""


def extract_text(pdf_file) -> str:
    reader = PdfReader(pdf_file)
    return "\n".join(page.extract_text() or "" for page in reader.pages)


def analyze(resume: str, jd: str) -> dict:
    client = genai.Client(api_key=API_KEY)
    prompt = PROMPT.format(
        resume=resume,
        jd_clause=" against the job description" if jd else "",
        jd_block=f"\nJOB DESCRIPTION:\n{jd}" if jd else "",
    )
    resp = client.models.generate_content(
        model=MODEL,
        contents=prompt,
        config={"response_mime_type": "application/json"},
    )
    return json.loads(resp.text)

def show_list(title: str, items: list | None):
    st.subheader(title)
    for item in items or ["—"]:
        st.markdown(f"- {item}")


st.set_page_config(page_title="AI Resume Analyzer", page_icon="📄", layout="wide")
st.title("📄 AI Resume Analyzer")

if not API_KEY:
    st.error("GEMINI_API_KEY not found. Add it to a .env file (see README).")
    st.stop()

col1, col2 = st.columns(2)
with col1:
    pdf = st.file_uploader("Upload resume (PDF)", type="pdf")
with col2:
    jd = st.text_area("Job description (optional)", height=200)

if st.button("Analyze", type="primary", disabled=pdf is None):
    resume_text = extract_text(pdf)
    if not resume_text.strip():
        st.error("Couldn't read text from this PDF (it may be a scanned image).")
        st.stop()

    with st.spinner("Analyzing..."):
        try:
            result = analyze(resume_text, jd.strip())
        except Exception as e:
            st.error(f"Analysis failed: {e}")
            st.stop()

    score = int(result.get("ats_score", 0))
    st.metric("ATS Score", f"{score}/100")
    st.progress(score / 100)
    st.info(result.get("summary", ""))

    a, b = st.columns(2)
    with a:
        show_list("✅ Strengths", result.get("strengths"))
        show_list("🔑 Missing keywords", result.get("missing_keywords"))
    with b:
        show_list("⚠️ Weaknesses", result.get("weaknesses"))
        show_list("🎯 Suitable roles", result.get("suitable_roles"))
    show_list("💡 Suggestions", result.get("suggestions"))

    with st.expander("Extracted resume text"):
        st.text(resume_text)
