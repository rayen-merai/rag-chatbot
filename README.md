# Course assistant

A Streamlit chat app that answers questions from course documents in English,
French, or Arabic. It retrieves relevant passages from a local ChromaDB
collection, asks a local Ollama model to answer using those passages, and shows
the source file and page for each answer.

## Features

- Retrieval-augmented answers grounded in your course documents
- Source excerpts with file names and page numbers
- English, French, and Arabic question support
- Frutiger Aero-inspired interface and Google Fonts typography
- Local embeddings, vector database, and language model

## Requirements

- Python and pip
- [Ollama](https://ollama.com/) installed and running
- The `qwen3.5:4b` model available in Ollama

## Setup

Clone the repository and open a terminal in its root directory. Create and
activate a virtual environment, then install the Python dependencies:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

If PowerShell prevents environment activation, you can invoke the environment's
Python directly as `.\venv\Scripts\python.exe`.

Download the language model and start Ollama:

```powershell
ollama pull qwen3.5:4b
```

The embedding model (`paraphrase-multilingual-MiniLM-L12-v2`) is downloaded
automatically by Sentence Transformers the first time the document index is
built or the app is run.

## Add and index course documents

Place PDF course documents in `data/pdfs/`. The text extraction and indexing
scripts use paths relative to the repository root. Run them in this order:

```powershell
python src/extract.py
python src/clean.py
python src/chunk.py
python src/index.py
```

This extracts page text, cleans it, splits it into overlapping chunks, and
builds the local ChromaDB collection used by the app. Re-run these steps after
adding or changing PDFs.

## Run the app

From the repository root, with Ollama running and the document index built:

```powershell
streamlit run app.py
```

Streamlit prints a local URL (usually `http://localhost:8501`) to open in your
browser. The interface loads its Google Fonts from the internet.

## Project layout

```text
app.py                  Streamlit chat interface
src/
  rag.py                Retrieval and Ollama question answering
  extract.py            Extract text from PDF pages
  clean.py              Clean extracted page text
  chunk.py              Split pages into indexed passages
  index.py              Create the ChromaDB collection
data/
  pdfs/                 Input course PDFs
  text/                 Extracted page text
  clean/                Cleaned page text
  chunks.csv            Passages prepared for indexing
chroma_db/              Local vector database (generated)
.streamlit/config.toml  Streamlit theme configuration
```

The ChromaDB database and some intermediate data are local generated files and
may not be present in a fresh clone. Build the index using the steps above
before starting the app.
