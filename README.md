# TripMate — Agentic AI Travel Assistant

## Overview

TripMate is an agentic AI travel assistant that answers destination-related questions using Retrieval-Augmented Generation (RAG) and live weather information.

The agent dynamically decides which tools to use based on the user's query. It can use the destination knowledge base, weather API, or both tools together.

## Tech Stack

- Python 3.10+
- LangGraph — Agent orchestration
- LangChain — Agent Integration with LLM
- Google Gemini — LLM and embeddings
- ChromaDB — Vector database
- Open-Meteo — Free weather API
- Streamlit — User interface
- Pytest — Testing

![alt text](<app/TripMate Travel Assistant Architecture.png>)

## Architecture

```text
                 User
                  |
             Streamlit UI
                  |
             LangGraph Agent
                  |
              Gemini LLM
                  |
          Dynamic Tool Selection
             /          \
            /            \
       RAG Tool        Weather Tool
          |                 |
       Retriever         Open-Meteo
          |
       ChromaDB
            \             /
             \           /
             Final Response
                  |
              Streamlit
```

### RAG Ingestion

```text
Destination Documents
        |
   Document Loader
        |
    Text Chunker
        |
  Gemini Embeddings
        |
     ChromaDB
```

## Project Features

- Dynamic LLM-based tool selection.
- Destination knowledge retrieval using RAG.
- Weather forecasts using Open-Meteo.
- Multi-tool reasoning for questions such as packing recommendations.
- Scope awareness for unsupported requests.
- Input validation and exception handling.
- Structured tool execution logs.
- Unit and integration tests.

## Available Tools

### 1. search_destination_guide(query: str) -> List[str]

Searches the destination knowledge base and returns relevant information about visa requirements, local customs, safety, and travel guidance.

### 2. get_weather_forecast(city: str, date_or_month: str) -> dict

Retrieves weather information for a destination and date/month using Open-Meteo.

## Setup

Clone the repository:

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd TripMate
```

Create and activate a virtual environment:

**Windows:**

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Configure environment variables by copying `.env.example` to `.env` and adding your Gemini API key and other required settings.

## Run the Project

### Step 1: Build the RAG Knowledge Base

```bash
python -m index_destination_guides
```

Run this when destination documents are added or updated.

### Step 2: Launch Streamlit

```bash
python -m streamlit run app/ui/streamlit_app.py
```

## Run Tests

```bash
python -m pytest -v
```

## Example Queries

**Destination RAG:**
- What are the visa requirements for Tokyo?

**Weather:**
- What is the weather in Paris in January?

**Multi-tool:**
- What should I pack for Tokyo in January?

**Out of scope:**
- Can you book a flight to Tokyo?

## Design Decisions

- LangGraph provides structured agent orchestration and dynamic tool execution.
- Gemini handles tool selection and response generation.
- ChromaDB provides persistent vector storage for destination knowledge.
- Open-Meteo avoids paid weather API dependencies.
- Streamlit provides a lightweight demonstration interface.

## Limitations

- Destination answers are limited to the supplied knowledge base.
- Weather forecasts depend on API availability and forecast coverage.
- Flight bookings and reservations are not supported.
- The application is designed as an assessment prototype.

## Future Improvements

- Add more destination knowledge sources.
- Introduce caching for repeated queries.
- Add conversation memory.
- Improve retrieval with metadata filtering and reranking.
- Add monitoring and evaluation for tool selection.

## Scalability Considerations

- **Larger knowledge base:** Use metadata filtering, optimized vector indexes, and distributed vector storage.
- **Repeated queries:** Cache similar queries and tool results.
- **LLM costs:** Use smaller models for simpler requests, caching, and prompt optimization.
- **Tool-selection latency:** Use concise tool descriptions, limit irrelevant tools, and parallelize independent tool calls when appropriate.

## Testing

The test suite covers individual tools, agent tool selection, error handling, and an end-to-end multi-tool workflow.