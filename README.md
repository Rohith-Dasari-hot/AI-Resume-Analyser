# AI Resume Analyzer

Upload a PDF resume (+ optional job description) and get a local ATS score, strengths, weaknesses, missing keywords and suggestions using Python-based skill extraction and TF-IDF matching.

## Run it (Windows)
1. Unzip this folder (right-click the zip, then Extract All).
2. In VS Code: File > Open Folder > select `resume-analyzer`.
3. Open the terminal (Ctrl + `) and type:
   ```
   run.bat
   ```
   Or just double-click `run.bat` in File Explorer.
4. The first time, it creates the virtual environment and installs the local Python dependencies.
5. Your browser opens at http://localhost:8501. Upload a resume and click Analyze Resume.

Next time, just run `run.bat` again; it starts in seconds.

## Tech
Python, Streamlit, scikit-learn, pypdf

## How matching works

The app runs entirely locally by default after the Python dependencies are installed. It extracts a curated set of technical and professional skills, compares required and resume skills, extracts job-description keywords, and calculates TF-IDF/cosine similarity between the resume and job description.

Gemini is optional. Add `GEMINI_API_KEY` and optionally `GEMINI_MODEL` to `.env`, then use **Ask Gemini AI** after running the local analysis. Without a key, the complete local workflow remains available.

## Deploy to Streamlit Community Cloud

1. Push the project to a GitHub repository. Keep `.env`, `.streamlit/secrets.toml`, and `venv/` out of Git; `.gitignore` excludes these local files.
2. In [Streamlit Community Cloud](https://share.streamlit.io/), create an app from the repository, select the branch, and set the main file to `app.py`.
3. Deploy. Cloud installs the app dependencies from `requirements.txt`; local resume analysis works without Gemini credentials.
4. To enable Gemini, open the deployed app's settings and add secrets in TOML format:

Live Link:https://ai-resume-analyser-e4tx8hnpm89cj2uuo87sgo.streamlit.app/

   ```toml
   GEMINI_API_KEY = "your-new-key"
   GEMINI_MODEL = "gemini-2.5-flash"
   ```

5. Save the settings and restart the app. Never commit API keys or resume files to the repository.
