# RAG Mini-Project: Impact of Short-Form Media on the Brain

## Description

A Retrieval-Augmented Generation (RAG) assistant built with Python and Streamlit. It answers questions about research papers studying the effects of short-form videos on attention, memory, and cognitive function.

The assistant retrieves relevant passages from a collection of PDF documents and generates answers based on the retrieved information. Each answer includes the document name and page number. If the information is not available in the corpus, the assistant indicates that it cannot find the answer.

## Features

- **PDF Processing:** Extracts and cleans text from PDF documents using PyMuPDF.
- **Text Chunking:** Splits documents into 500-character chunks with a 50-character overlap, while preserving source and page metadata.
- **Embeddings:** Uses Sentence Transformers (`all-MiniLM-L6-v2`) to generate 384-dimensional embeddings.
- **Vector Indexing:** Stores embeddings using NumPy in `vectors.npy`, with text and metadata stored in `chunks.json`.
- **Semantic Retrieval:** Retrieves the three most relevant chunks using cosine similarity.
- **Grounded Answer Generation:** Uses the Groq API to generate answers based on retrieved passages only.
- **Source Citations:** Displays document names and page numbers used to generate answers.
- **Insufficient Information Handling:** If the best similarity score is below the configured threshold, the assistant indicates that the information was not found.
- **Streamlit Interface:** Provides a chat interface, conversation history, and a sidebar displaying retrieved passages and similarity scores.

## Project Structure

```text
RAG_Project/
├── corpus/             # PDF research documents
├── app.py              # Streamlit application
├── ingestion.py        # PDF loading and text extraction
├── indexing.py         # Chunking, embeddings and indexing
├── retrieval.py        # Semantic search and retrieval
├── generation.py       # Prompt construction and answer generation
├── config.py           # Project configuration
├── requirements.txt    # Python dependencies
├── SOURCES.md          # Corpus references and links
├── vectors.npy         # Generated vector index
├── chunks.json         # Generated text chunks and metadata
└── README.md
```

## Installation

### 1. Clone the repository

```bash
git clone 
cd RAG_Project
```

### 2. Create a virtual environment (recommended)

```bash
python -m venv venv
```

Activate it:

**Windows:**
```powershell
venv\Scripts\activate
```

**Mac/Linux:**
```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure the Groq API key

Create an API key from [Groq Console](https://console.groq.com/).

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Make sure the application loads the environment variable using `python-dotenv`:

```python
from dotenv import load_dotenv
import os

load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
```

Do not upload your `.env` file or expose your API key on GitHub.

## Usage

### 1. Build the index

Run the ingestion script:

```bash
python ingestion.py
```

This extracts text from the PDFs, creates chunks and embeddings, and generates:

- `vectors.npy`
- `chunks.json`

Run this step again whenever the corpus changes.

### 2. Launch the application

```bash
streamlit run app.py
```

### 3. Open the interface

Visit:

http://localhost:8501

You can now ask questions about the research documents.

## Configuration

Project settings are defined in `config.py`.

| Parameter | Value | Description |
|---|---|---|
| `CHUNK_SIZE` | 500 | Number of characters per chunk |
| `CHUNK_OVERLAP` | 50 | Overlap between consecutive chunks |
| `TOP_K` | 3 | Number of chunks retrieved |
| `MIN_SCORE` | 0.3 | Minimum similarity threshold |
| `EMBEDDING_MODEL_NAME` | `all-MiniLM-L6-v2` | Embedding model |
| `LLM_MODEL` | Defined in config.py | Groq language model |

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| Streamlit | User interface |
| PyMuPDF | PDF text extraction |
| LangChain | Text splitting |
| Sentence Transformers | Text embeddings |
| NumPy | Vector storage and similarity search |
| Groq API | Answer generation |

## Corpus

The project uses four research documents related to short-form video consumption and its effects on cognitive functions.

| # | Document | Pages |
|---|---|---:|
| 1 | Fragmented Learning from Short Videos Modulates Neural Activity and Connectivity During Memory Retrieval | 8 |
| 2 | Scroll Immersion and Short-Form Video Use: Predictors of Attention, Memory, and Fatigue Among Saudi Social Media Users | 16 |
| 3 | Rizwan Shaheer – Master's Thesis on Attention Span Dynamics in Short-Form Social Media Content | 75 |
| 4 | Taming the Endless Scroll? Short-Form Videos, Digital Routines and Neurocognitive Outcomes in Youth: A Systematic Literature Review | 17 |

Full document links and references are available in `SOURCES.md`.

## Limitations

- Answer quality depends on the quality of PDF text extraction and the retrieved passages.
- The similarity threshold (`MIN_SCORE`) was manually configured and may not work equally well for every question.
- The system can only answer using information available in the indexed corpus.
- Retrieved passages may not contain enough context to support every detail in an answer.
- The system does not replace professional scientific or medical evaluation.

## Author

**Rahma Essaiem**  
5 DS Anglo