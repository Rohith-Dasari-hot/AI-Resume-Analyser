# AI Resume Analyzer

Upload a PDF resume (+ optional job description) and get an ATS score, strengths, weaknesses, missing keywords and suggestions, powered by Google Gemini.

## Run it (Windows)
1. Unzip this folder (right-click the zip, then Extract All).
2. In VS Code: File > Open Folder > select `resume-analyzer`.
3. Open the terminal (Ctrl + `) and type:
   ```
   run.bat
   ```
   Or just double-click `run.bat` in File Explorer.
4. The first time, it installs everything and asks for your free Gemini key (https://aistudio.google.com/apikey).
5. Your browser opens at http://localhost:8501. Upload a resume and click Analyze.

Next time, just run `run.bat` again; it starts in seconds.

## Tech
Python, Streamlit, Google Gemini, pypdf
Live Link:https://rohith-ai-resume-analyser-ikewbdzguz.streamlit.app/
