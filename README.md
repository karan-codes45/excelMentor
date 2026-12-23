<div align="center">

# 📊 ExcelMentor

### Your AI-powered guide to Microsoft Excel

Learn formulas, troubleshoot errors, understand PivotTables, and explore advanced Excel tools through a conversational assistant.

[![Live Demo](https://img.shields.io/badge/🚀_Live_Demo-Open_ExcelMentor-1f8b4c?style=for-the-badge)](https://excelmentor-13.streamlit.app/)
[![GitHub](https://img.shields.io/badge/GitHub-Repository-181717?style=for-the-badge&logo=github)](https://github.com/karan-codes45/excelMentor)

</div>

---

## 👀 Preview

<p align="center">
  <a href="https://excelmentor-13.streamlit.app/">
    <img src="assets/excelmentor-demo.webp" alt="ExcelMentor chatbot interface showing an Excel question and a step-by-step answer" width="100%">
  </a>
</p>

<p align="center"><em>Ask an Excel question and get a clear, conversational explanation.</em></p>

---

## 💡 About the Project

**ExcelMentor** is an AI-powered Excel learning assistant built to help students and professionals understand Microsoft Excel more easily.

Instead of searching through multiple tutorials, users can ask questions in natural language and receive explanations, examples, and step-by-step guidance. The application uses a **Retrieval-Augmented Generation (RAG)** workflow to retrieve relevant information from an Excel reference PDF and provide it to the language model as context.

The assistant is designed for learning and guidance. It explains how to perform tasks in Excel; it does not directly open, edit, or execute operations on an Excel workbook.

## ✨ Key Features

- **Conversational Excel help** — ask questions in natural language.
- **Formula guidance** — understand Excel formulas and functions such as `XLOOKUP`.
- **Step-by-step instructions** — learn tasks such as creating PivotTables.
- **Error troubleshooting** — get help understanding common Excel errors such as `#N/A`.
- **Data preparation guidance** — learn ways to clean and organise messy data.
- **Advanced Excel topics** — ask about PivotTables, charts, Power Query, Power Pivot, DAX, and VBA.
- **Context-aware follow-ups** — continue a conversation with short follow-up questions.
- **Streaming responses** — see the assistant's answer as it is generated.
- **Suggested questions and clear-chat control** — get started quickly and reset the conversation when needed.
- **Retrieval evaluation utility** — use `eval.py` to inspect retrieval scores.

## 🧠 How It Works

ExcelMentor follows a Retrieval-Augmented Generation (RAG) pipeline:

```mermaid
flowchart TD
    A["Excel reference PDF(s)"] --> B["PDF text extraction"]
    B --> C["Text cleaning and chunking"]
    C --> D["Sentence Transformer embeddings"]
    D --> E["FAISS vector index"]
    U["User asks an Excel question"] --> Q["Question embedding"]
    Q --> R["Retrieve relevant text chunks"]
    E --> R
    R --> P["Build prompt with conversation context"]
    P --> L["Groq-hosted language model"]
    L --> O["Stream the answer in Streamlit"]
```

### Request flow

1. Excel reference PDFs are read and split into smaller text chunks.
2. `all-MiniLM-L6-v2` converts the chunks into embeddings.
3. FAISS stores and searches the embeddings.
4. When a user asks a question, the application retrieves the most relevant chunks.
5. The retrieved context and recent conversation are passed to the Groq API.
6. The generated response is streamed in the Streamlit chat interface.

> **Note:** Retrieval provides reference context, but generated answers can still be inaccurate. Verify important formulas and steps in your Excel version.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core application logic |
| Streamlit | Interactive chat interface |
| Groq API | Language-model inference |
| Sentence Transformers (`all-MiniLM-L6-v2`) | Text embeddings |
| FAISS | Similarity search over embedded text |
| PyPDF | Extracting text from PDF reference material |
| SQLite | Logging questions, answers, and retrieval scores |
| python-dotenv | Loading local environment variables |

## 📁 Project Structure

```text
excelMentor/
│
├── .streamlit/          # Streamlit configuration
├── data/                # PDF knowledge-base files
├── .env.example         # Example environment configuration
├── .gitignore
├── app.py               # Streamlit user interface
├── config.py            # Model, paths, and retrieval settings
├── db.py                # SQLite chat logging
├── eval.py              # Retrieval evaluation utility
├── ingest.py            # PDF ingestion and FAISS index creation
├── rag.py               # Retrieval, prompt construction, and Groq calls
└── requirements.txt     # Python dependencies
```

## 🚀 Run Locally

### 1. Clone the repository

```bash
git clone https://github.com/karan-codes45/excelMentor.git
cd excelMentor
```

### 2. Create and activate a virtual environment

**Windows**

```bash
python -m venv venv
venv\Scripts\activate
```

**macOS / Linux**

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the Groq API key

Create a `.env` file in the project root using `.env.example` as a template.

Add your API key:

```env
GROQ_API_KEY=your_groq_api_key
# Optional: set a model available to your Groq account
GROQ_MODEL=openai/gpt-oss-120b
```

Get an API key from the [Groq Console](https://console.groq.com/keys).

**Keep your API key private.** Do not commit `.env` or expose the key in frontend code.

### 5. Build the knowledge index

Place your Excel reference PDF files inside the `data/` directory, then run:

```bash
python ingest.py
```

Run ingestion again whenever you change the source PDFs or chunking settings.

### 6. Start the application

```bash
streamlit run app.py
```

Open the local URL printed in your terminal (usually `http://localhost:8501`).

## ⚙️ Configuration

The main settings are maintained in `config.py`, including:

- Embedding model: `all-MiniLM-L6-v2`
- Chunk size and overlap
- Number of retrieved chunks (`TOP_K`)
- Minimum retrieval similarity score (`MIN_SCORE`)
- Groq model name
- Number of recent conversation turns retained

Adjust retrieval settings carefully and use `eval.py` to compare retrieval behaviour after changes.

## ☁️ Deployment

The application is deployed on **Streamlit Community Cloud**.

👉 **Live application:** https://excelmentor-13.streamlit.app/

To deploy your own copy:

1. Fork or clone this repository.
2. Create a new app in [Streamlit Community Cloud](https://share.streamlit.io/).
3. Select the repository, branch, and `app.py` as the entry point.
4. Add `GROQ_API_KEY` under the app's **Secrets** settings.
5. Deploy the application.

The app can build the FAISS index on first startup if the index is not already present. Make sure the required PDF files in `data/` are included in the deployed repository.

## ⚠️ Current Scope & Limitations

- ExcelMentor is an **Excel learning assistant**, not an Excel automation tool.
- It provides instructions and examples; it does not directly modify spreadsheets.
- Answer quality depends on the reference PDFs, retrieval quality, model behaviour, and the user's Excel version.
- Groq API access is subject to model availability, rate limits, and account quotas.
- The current interface is focused on text-based questions and answers.

## 🔭 Possible Future Improvements

- Add more verified Excel learning resources.
- Display retrieved source titles and page references with answers.
- Add hybrid keyword + semantic retrieval for exact formula names and error codes.
- Build a larger evaluation set to measure retrieval relevance and answer quality.
- Add optional spreadsheet upload and data-aware explanations.
- Add user feedback to identify incorrect or unhelpful responses.

## 🎯 What This Project Demonstrates

This project brings together several practical AI application concepts:

- Building a RAG pipeline from PDF reference material.
- Creating and searching vector embeddings.
- Integrating a hosted LLM API.
- Managing conversational context.
- Building an interactive Python application.
- Logging interactions and inspecting retrieval scores.
- Deploying an AI application to the cloud.

## 🤝 Contributing

Contributions, suggestions, and issue reports are welcome.

1. Fork the repository.
2. Create a feature branch.
3. Make your changes.
4. Open a pull request with a clear description.

## 👨‍💻 Author

**Karan Pawar**

- GitHub: [@karan-codes45](https://github.com/karan-codes45)
- Project: [ExcelMentor](https://github.com/karan-codes45/excelMentor)
- Live Demo: [Try ExcelMentor](https://excelmentor-13.streamlit.app/)

---

<div align="center">

**If you find this project useful, consider giving the repository a ⭐**

Made with Python, RAG, and a passion for making Excel easier to learn.

</div>
