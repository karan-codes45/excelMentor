# ExcelMentor

A chatbot that teaches Excel. Streamlit, FAISS, all-MiniLM-L6-v2 and the Groq API.

## Run (Windows)
    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    copy .env.example .env        (then paste your key from console.groq.com)
    python ingest.py
    streamlit run app.py

## Files
- app.py: chat interface
- rag.py: search and Groq call
- ingest.py: PDF to search index
- eval.py: retrieval scores
- db.py: SQLite chat log
- config.py: model and search settings

After changing the PDF or chunk settings, run `python ingest.py` again.

## Deploy on Streamlit Cloud
Push to GitHub, create an app with `app.py`, and add `GROQ_API_KEY = "..."` under Secrets.
