# Meeting Insights Extractor

A Streamlit application that extracts actionable insights from meeting recordings using AI. This application integrates both frontend and backend functionality into a single Streamlit app for simplicity.

## Features

- Audio/video file upload and processing
- Speech-to-text conversion using Whisper
- Information extraction using LLMs (Llama-3.1-8B-Instruct)
- Persistent storage with ChromaDB vector database
- Search functionality using vector embeddings
- User-friendly Streamlit interface

## Technology Stack

- Streamlit for user interface and application framework
- Whisper model for speech-to-text conversion
- Llama-3.1-8B-Instruct for information extraction
- ChromaDB for vector storage and search
- Sentence Transformers for embeddings

## Project Structure

```
.
├── app.py                  # Main integrated Streamlit application
├── backend/
│   ├── models/
│   │   ├── __init__.py
│   │   └── models.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── extraction.py   # LLM-based insight extraction
│   │   ├── storage.py      # ChromaDB storage and retrieval
│   │   └── transcription.py # Whisper speech-to-text
│   ├── utils/
│   │   ├── __init__.py
│   │   └── utils.py
│   └── __init__.py
├── data/
│   ├── uploads/           # Storage for uploaded files
│   └── chroma_db/         # Vector database storage
├── config.py              # Configuration settings
├── test_app.py
├── .env
└── requirements.txt
```

## Setup Instructions

1. Clone the repository
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Start the application (both backend and frontend):
   ```
   python run.py
   ```

## Usage

1. Open the Streamlit application in your browser at http://localhost:8501
2. Upload an audio/video file of a meeting recording
3. Wait for processing (transcription and analysis)
4. View and search through extracted insights