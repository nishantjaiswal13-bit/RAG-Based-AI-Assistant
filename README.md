# RAG-Based Desktop AI Assistant

A Windows-friendly MCA project that lets users upload PDF, DOCX, and TXT files, creates a local FAISS knowledge base, retrieves relevant chunks, and uses Groq to answer only from that document context. The GUI shows the source filename and PDF page number when available.

## Features

- Modern responsive CustomTkinter desktop interface
- Multi-file PDF, DOCX, and TXT upload with friendly validation messages
- Page-aware PDF extraction using PyPDF and DOCX extraction using `python-docx`
- Configurable LangChain chunking, Sentence Transformers `all-MiniLM-L6-v2` embeddings, and persistent FAISS vector search
- Existing knowledge base loads automatically at startup
- Groq answer generation with document-grounded prompt and limited conversation history
- Source display, clear chat, rebuild knowledge base, logging, and background workers so the interface stays responsive
- Offline unit/integration tests with deterministic embeddings and a fake LLM; no Groq key needed for those tests

## Architecture and RAG workflow

```text
Upload files → copy safely to data/documents → extract text + metadata
           → LangChain chunks → all-MiniLM-L6-v2 embeddings → FAISS (saved locally)

Question → embedding → FAISS top-k retrieval → context with source labels
         → Groq → answer + retrieved source list
```

`rag/pipeline.py` coordinates the workflow. The UI only talks to that pipeline through background threads. Settings live only in `config/settings.py`.

## Project structure

```text
main.py                         Application entry point
app/                            GUI, chat widgets, and background worker helper
rag/                            Loaders, splitting, embeddings, FAISS, retrieval, Groq, pipeline
config/settings.py              Central configuration
data/documents/                 Uploaded files (includes a small sample TXT)
data/vectorstore/               Generated local FAISS index (ignored by Git)
logs/app.log                    Runtime log (ignored by Git)
tests/                          Offline unit and integration tests
```

## Installation (Windows / PowerShell)

Use Python 3.11 or newer. Python 3.11 or 3.12 is recommended if a package has not yet published wheels for your installed Python version.

```powershell
cd "C:\mini project"
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks activation for the current session, run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
```

## Groq setup

1. Create an API key in [GroqCloud](https://console.groq.com/keys).
2. Copy `.env.example` to a new file named `.env` in the project root.
3. Set the key (do not add quotes):

```env
GROQ_API_KEY=your_real_key_here
```

`.env` is ignored by Git and the key is never displayed or logged. The app can start without it, but answering a question will show a clear setup message until it is present.

## Run the assistant

```powershell
python main.py
```

1. Click **Upload Documents** and select one or more PDF, DOCX, or TXT files.
2. Wait for the status to return to **Ready**. The sidebar reports document and chunk counts.
3. Ask a question. Press Enter to send; Shift+Enter adds a new line.
4. Read the answer and its **Sources** below it.
5. **Clear Chat** removes conversation history but leaves the knowledge base intact. **Rebuild Knowledge Base** reprocesses every file saved under `data/documents` without deleting originals.

For an immediate offline demonstration, upload the included `assets/sample_project_info.txt`, then ask: `What is the main objective of this project?`

## Configuration

Edit `config/settings.py` to change the Groq model, embedding model, chunk size/overlap, retrieval `top_k`, local paths, or maximum remembered chat turns. Values are deliberately centralized.

## Tests

With the virtual environment active:

```powershell
pytest -q
```

The suite tests configuration, TXT/DOCX loading, chunking, cached embedding initialization, real FAISS build/save/load, retrieval/source formatting, and a complete offline path from document ingestion through fake LLM answer generation. The production pipeline uses the actual Groq LangChain integration; live Groq validation needs a valid API key and network access.

## Troubleshooting

- **“Groq is not configured”**: create `.env`, set `GROQ_API_KEY`, and restart the program.
- **Embedding model cannot load**: confirm dependencies are installed and allow the first run to download the Sentence Transformers model. Afterwards it is cached by Sentence Transformers.
- **No extractable text**: scanned/image-only PDFs need OCR before upload; this project intentionally processes textual PDFs.
- **Groq request fails**: check the API key, internet connection, Groq model availability, API quota, and `logs/app.log`.
- **No saved knowledge base**: this is normal on the first start. Upload a document or use the included sample.
- **FAISS install issue on a very new Python version**: use a Python 3.11 or 3.12 virtual environment, then repeat installation.

## Future enhancements

Add OCR for scanned PDFs, document removal in the UI, streaming answers, citations linked to document previews, configurable model controls, and hybrid/BM25 retrieval.

## Security notes

The application does not hard-code API keys, does not commit `.env`, validates supported types, keeps uploaded filenames as safe basenames, and never deletes original uploaded documents during an index rebuild.
