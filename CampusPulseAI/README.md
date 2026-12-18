# CampusPulse AI — Render Edition

**Smart Syllabus & Exam-Prep Assistant** built with Python and Streamlit. This edition runs in the cloud and does not require local model software: no Ollama, no LM Studio, no local model downloads, and no OpenAI API.

## How it works

- **Groq Cloud** generates grounded answers, summaries, mock exams, answer evaluations, topic analysis, and revision plans.
- **Built-in TF-IDF search** retrieves relevant sections from the uploaded course materials. No embedding model or vector database is required.
- **PyMuPDF, python-docx, python-pptx** extract selectable text from PDF, DOCX, PPTX, and TXT files.
- **Streamlit** provides the interactive web interface.

> A Groq API key is required for generative AI features. Groq has a free developer tier with account-specific rate limits; availability and quotas can change. Store the key only as a Render environment variable. Never commit a real API key.

## Features

1. Upload syllabus PDFs, lecture notes, PPTs, DOCX and TXT files.
2. Build an in-memory TF-IDF search index and retrieve relevant document sections.
3. Ask questions grounded in uploaded documents, with supporting sections shown.
4. Generate module summaries in beginner-friendly, concise, detailed, or VTU exam-note style.
5. Generate MCQ and short-answer mock examinations and obtain feedback on submitted answers.
6. Analyse syllabus and available PYQ evidence, distinguishing observed patterns from suggestions.
7. Create a day-by-day revision plan from uploaded topics and the exam date.

## Deploy this folder to Render

This project is stored in the `CampusPulseAI/` subfolder of the existing GitHub repository. Create a **Web Service** manually (do not use the repository-root Blueprint, because the repository already has a separate root-level `render.yaml`).

1. Open [Render](https://dashboard.render.com/) and choose **New → Web Service**.
2. Connect the GitHub repository `Amithr17/amith-portfolio`.
3. Set **Root Directory** to `CampusPulseAI`.
4. Set **Runtime** to `Python 3`.
5. Set **Build Command** to `pip install -r requirements.txt`.
6. Set **Start Command** to `streamlit run app.py --server.address 0.0.0.0 --server.port $PORT`.
7. Choose the **Free** instance for a college demonstration.
8. In **Environment**, add `GROQ_API_KEY` with a key created at [Groq Console](https://console.groq.com/). Optionally set `GROQ_MODEL` to `openai/gpt-oss-20b`.
9. Deploy. Render will provide a public `onrender.com` URL.

The included `render.yaml` documents the service settings. Because the repository has an existing root-level Blueprint, use the manual Web Service flow above and set the root directory to `CampusPulseAI`.

## Run locally (optional)

Python 3.11 is recommended.

```bash
python -m venv .venv
```

Windows PowerShell:
```powershell
.venv\Scripts\Activate.ps1
```

macOS/Linux:
```bash
source .venv/bin/activate
```

Install dependencies:
```bash
python -m pip install -r requirements.txt
```

Copy `.env.example` to `.env`, add your Groq key, then run:
```bash
streamlit run app.py
```

Open `http://localhost:8501`.

## Free-tier limitations and data handling

- Render Free web services spin down after 15 minutes without inbound traffic; waking may take about a minute.
- Render Free web-service filesystems are ephemeral. Uploaded files and local changes are lost on restart, spin-down, or redeploy.
- Uploaded course documents and the TF-IDF index exist only in the Streamlit session memory. Re-upload and re-index after a reset.
- No login or multi-user account system is included. Do not upload sensitive or confidential academic records.
- Groq Free-tier limits are enforced by Groq and may change. When a limit is reached, wait for it to reset or review Groq's current plan options.

## Security

- Keep `GROQ_API_KEY` only in Render Environment or an untracked local `.env` file.
- `.env` and Streamlit secrets are ignored by Git.
- Never paste API keys into source files, GitHub commits, or screenshots.

## Tests

```bash
python -m pip install pytest
python -m pytest -q
```

## Project structure

```text
CampusPulseAI/
├── app.py
├── ai_engine.py
├── ingestion.py
├── retrieval.py
├── requirements.txt
├── render.yaml
├── .env.example
├── .gitignore
├── README.md
└── tests/
    └── test_campuspulse.py
```

## Academic note

CampusPulse AI uses information retrieval (TF-IDF) to find relevant course material and a hosted large language model for generation. The system prompt asks the model to answer from retrieved passages and disclose gaps. AI output is a study aid, not an official faculty answer key. Validate important facts against course materials.
