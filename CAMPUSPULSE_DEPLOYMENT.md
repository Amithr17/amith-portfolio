# CampusPulse AI — Render deployment

This branch contains the Render-ready CampusPulse AI source archive split into two binary parts due to the GitHub file tooling. Render joins the parts and extracts the ZIP during build.

## What it does
- Uploads and extracts selectable-text PDF, TXT, DOCX and PPTX study documents.
- Splits files into source-labelled sections.
- Builds a lightweight TF-IDF search index locally in Python (no Ollama, LM Studio, local model, or embeddings service).
- Uses Groq Cloud chat completions for grounded Q&A, summaries, mock exams, answer grading, syllabus/PYQ topic analysis and study plans.
- Keeps source names and available page/slide references alongside retrieved passages.

## Deploy on Render
1. Sign in to Render and connect your GitHub account.
2. Choose **New → Blueprint**.
3. Select repository `Amithr17/amith-portfolio` and branch `campuspulse-render-deploy`.
4. Render should detect the root `render.yaml` and propose a web service named `campuspulse-ai`.
5. Create a Groq API key at https://console.groq.com/ .
6. In Render service Environment settings, set `GROQ_API_KEY` to that secret. Do not commit API keys to GitHub.
7. Deploy and open the generated `onrender.com` URL.

## Service commands
Build: reconstruct `CampusPulseAI_Source.zip` from the two repository parts, extract to `app_src`, and install `app_src/requirements.txt`.

Start: `streamlit run app_src/app.py --server.address 0.0.0.0 --server.port $PORT`.

## Free-tier limitations
- Render free web services may sleep after inactivity and can take time to wake.
- Free service filesystem storage is ephemeral. Uploaded documents and the in-memory index are temporary and do not survive restarts/redeployments.
- Groq model availability and API rate limits depend on the provider/account. A Groq API key is required for generative features; no OpenAI API key is needed.
- Image-only/scanned PDFs require OCR, which is not included in this version.
- Answers are study aids, not official faculty keys. Verify important answers against the supplied course materials and faculty guidance.

## Local testing (optional)
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
# Set GROQ_API_KEY in a local .env file; never commit it.
streamlit run app.py
```
